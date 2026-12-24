
import csv
from pathlib import Path

from src.hr_assistant.database import get_connection


DATA_DIR = Path("data")


def clean_value(value):
    """Convert empty CSV values into None."""
    if value is None or value.strip() == "":
        return None

    return value.strip()


def load_employees():
    """Load employee records from CSV into PostgreSQL."""

    file_path = DATA_DIR / "employees.csv"

    query = """
        INSERT INTO employees (
            employee_id,
            name,
            email,
            office,
            employee_type,
            grade,
            manager_id,
            casual_left,
            sick_left,
            earned_left,
            optional_holidays_left,
            joined_on
        )
        VALUES (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (employee_id)
        DO UPDATE SET
            name = EXCLUDED.name,
            email = EXCLUDED.email,
            office = EXCLUDED.office,
            employee_type = EXCLUDED.employee_type,
            grade = EXCLUDED.grade,
            manager_id = EXCLUDED.manager_id,
            casual_left = EXCLUDED.casual_left,
            sick_left = EXCLUDED.sick_left,
            earned_left = EXCLUDED.earned_left,
            optional_holidays_left = EXCLUDED.optional_holidays_left,
            joined_on = EXCLUDED.joined_on;
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        rows = []

        for row in reader:
            rows.append((
                clean_value(row["employee_id"]),
                clean_value(row["name"]),
                clean_value(row["email"]),
                clean_value(row["office"]),
                clean_value(row["employee_type"]),
                clean_value(row["grade"]),
                clean_value(row["manager_id"]),
                clean_value(row["casual_left"]),
                clean_value(row["sick_left"]),
                clean_value(row["earned_left"]),
                clean_value(row["optional_holidays_left"]),
                clean_value(row["joined_on"])
            ))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, rows)

    print(f"Employees processed: {len(rows)}")


def load_holidays():
    """Load holiday records from CSV into PostgreSQL."""

    file_path = DATA_DIR / "holidays_2027.csv"

    query = """
        INSERT INTO holidays (
            holiday_date,
            holiday_name,
            office,
            holiday_type
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (holiday_date, holiday_name, office)
        DO UPDATE SET
            holiday_type = EXCLUDED.holiday_type;
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        rows = []

        for row in reader:
            rows.append((
                clean_value(row["date"]),
                clean_value(row["holiday"]),
                clean_value(row["office"]),
                clean_value(row["type"])
            ))

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(query, rows)

    print(f"Holidays processed: {len(rows)}")


def main():
    load_employees()
    load_holidays()

    print("\nReference data loading completed!")


if __name__ == "__main__":
    main()
