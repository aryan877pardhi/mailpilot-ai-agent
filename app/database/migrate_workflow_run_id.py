
from sqlalchemy import text
from app.database.database import engine

def migrate():
    with engine.begin() as connection:
        connection.execute(text("""
            ALTER TABLE agent_logs
            ADD COLUMN IF NOT EXISTS workflow_run_id VARCHAR(100);
        """))

        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS ix_agent_logs_workflow_run_id
            ON agent_logs (workflow_run_id);
        """))

    print("Migration successful: workflow_run_id added.")

if __name__ == "__main__":
    migrate()
