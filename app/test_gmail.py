
from app.services.gmail_service import fetch_emails


def main():

    print("\nMAILPILOT GMAIL CONNECTION")
    print("=" * 45)

    emails = fetch_emails(max_results=5)

    print("Emails retrieved:", len(emails))

    for index, email in enumerate(emails, start=1):

        print(f"\nEMAIL {index}")
        print("-" * 45)

        print("Sender:", email["sender"])
        print("Subject:", email["subject"])
        print("Date:", email["date"])
        print("Body:", email["body"][:500])


if __name__ == "__main__":

    main()
