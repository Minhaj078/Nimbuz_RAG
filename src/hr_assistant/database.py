
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Connect to the Nimbus PostgreSQL database."""

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def create_tables():
    """Create the tables required by the HR Assistant."""

    queries = [
        """
        CREATE EXTENSION IF NOT EXISTS vector;
        """,

        """
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            office TEXT NOT NULL,
            employee_type TEXT NOT NULL
        );
        """,

        """
        CREATE TABLE IF NOT EXISTS policy_chunks (
            id BIGSERIAL PRIMARY KEY,
            content TEXT NOT NULL,
            doc_name TEXT NOT NULL,
            section TEXT,
            office TEXT,
            employee_type TEXT,
            version TEXT,
            effective_date DATE,
            status TEXT NOT NULL DEFAULT 'active',
            chunk_index INTEGER,
            embedding VECTOR(384)
        );
        """,

        """
        CREATE TABLE IF NOT EXISTS leave_requests (
            id BIGSERIAL PRIMARY KEY,
            employee_id TEXT REFERENCES employees(employee_id),
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            reason TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,

        """
        CREATE TABLE IF NOT EXISTS holidays (
            id BIGSERIAL PRIMARY KEY,
            holiday_date DATE NOT NULL,
            holiday_name TEXT NOT NULL,
            office TEXT
        );
        """
    ]

    with get_connection() as conn:
        for query in queries:
            conn.execute(query)

    print("All database tables created successfully!")


if __name__ == "__main__":
    create_tables()

