import getpass
import os
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote_plus

from sqlalchemy import create_engine, URL, func
from sqlalchemy.orm import sessionmaker

from app.database.models import Base, Email, SentEmail
from app.database import email_repository


def main():
    password = getpass.getpass("PostgreSQL password: ")

    database_url = URL.create(
        drivername="postgresql+psycopg",
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database="mailpilot_test_db",
    )

    test_engine = create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10},
    )

    TestSession = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
    )

    original_session_local = email_repository.SessionLocal

    unique_id = uuid.uuid4().hex
    gmail_message_id = f"concurrency-test-{unique_id}"
    gmail_thread_id = f"thread-{unique_id}"

    email_id = None

    try:
        # Verify that this script is connected to the isolated test database.
        with test_engine.connect() as connection:
            database_name = connection.exec_driver_sql(
                "SELECT current_database()"
            ).scalar_one()

        if database_name != "mailpilot_test_db":
            raise RuntimeError(
                f"Wrong database: {database_name}. Test stopped."
            )

        print(f"Connected to: {database_name}")

        # Create model tables only in the test database.
        Base.metadata.create_all(bind=test_engine)

        # Insert one synthetic email.
        with TestSession() as db:
            email = Email(
                gmail_message_id=gmail_message_id,
                gmail_thread_id=gmail_thread_id,
                sender="concurrency-test@example.com",
                subject="PostgreSQL concurrency test",
                body="Synthetic test email. No real email will be sent.",
            )
            db.add(email)
            db.commit()
            db.refresh(email)
            email_id = email.id

        # Redirect repository sessions to the isolated test database.
        email_repository.SessionLocal = TestSession

        barrier = threading.Barrier(2)

        def attempt_claim():
            barrier.wait(timeout=10)

            try:
                result = email_repository.claim_send(
                    email_id=email_id,
                    original_gmail_message_id=gmail_message_id,
                    gmail_thread_id=gmail_thread_id,
                    recipient="test-recipient@example.com",
                    subject="Concurrency test",
                )
                return ("success", result)

            except ValueError as exc:
                return ("blocked", str(exc))

            except Exception as exc:
                return ("error", repr(exc))

        print("Starting two simultaneous claim_send() calls...")

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [
                executor.submit(attempt_claim),
                executor.submit(attempt_claim),
            ]
            results = [future.result(timeout=30) for future in futures]

        print("\nResults:")
        for result in results:
            print(result)

        successes = sum(
            1 for status, _ in results if status == "success"
        )
        blocked = sum(
            1 for status, _ in results if status == "blocked"
        )
        errors = sum(
            1 for status, _ in results if status == "error"
        )

        with TestSession() as db:
            reservation_count = (
                db.query(func.count(SentEmail.id))
                .filter(
                    SentEmail.original_gmail_message_id
                    == gmail_message_id
                )
                .scalar()
            )

            reservation = (
                db.query(SentEmail)
                .filter_by(
                    original_gmail_message_id=gmail_message_id
                )
                .first()
            )

            final_status = reservation.status if reservation else None

        print("\nVerification:")
        print(f"Successful claims: {successes}")
        print(f"Blocked claims: {blocked}")
        print(f"Unexpected errors: {errors}")
        print(f"Reservation rows: {reservation_count}")
        print(f"Reservation status: {final_status}")

        if (
            successes == 1
            and blocked == 1
            and errors == 0
            and reservation_count == 1
            and final_status == "sending"
        ):
            print("\nPASS: PostgreSQL prevented the duplicate claim.")
        else:
            print("\nFAIL: Expected exactly one successful claim.")
            raise SystemExit(1)

    finally:
        # Restore the original repository session factory.
        email_repository.SessionLocal = original_session_local

        # Delete only this script's synthetic records.
        if email_id is not None:
            with TestSession() as db:
                db.query(SentEmail).filter_by(
                    original_gmail_message_id=gmail_message_id
                ).delete(synchronize_session=False)

                db.query(Email).filter_by(id=email_id).delete(
                    synchronize_session=False
                )

                db.commit()

        test_engine.dispose()


if __name__ == "__main__":
    main()