
from app.database.database import engine, Base

# Import models so SQLAlchemy registers all tables
from app.database.models import (
    Email,
    EmailAnalysis,
    AgentLog,
    Approval,
    SentEmail,
)


def create_tables():
    Base.metadata.create_all(bind=engine)

    print("MailPilot database tables created successfully!")

    print("\nCreated tables:")

    for table_name in Base.metadata.tables:
        print("-", table_name)


if __name__ == "__main__":
    create_tables()
