
from datetime import date
from src.hr_assistant.database import get_connection


# 1. Get the logged-in employee's leave balance
def get_leave_balance(employee_id: str):
    query = """
        SELECT name, casual_left, sick_left,
               earned_left, optional_holidays_left
        FROM employees
        WHERE employee_id = %s;
    """

    with get_connection() as conn:
        row = conn.execute(query, (employee_id,)).fetchone()

    if not row:
        return {"error": "Employee not found"}

    return {
        "employee": row[0],
        "casual_leave": float(row[1] or 0),
        "sick_leave": float(row[2] or 0),
        "earned_leave": float(row[3] or 0),
        "optional_holidays": float(row[4] or 0)
    }


# 2. Get holidays for the employee's office
def list_holidays(employee_id: str):
    with get_connection() as conn:
        employee = conn.execute(
            "SELECT office FROM employees WHERE employee_id = %s",
            (employee_id,)
        ).fetchone()

        if not employee:
            return {"error": "Employee not found"}

        office = employee[0]

        rows = conn.execute(
            """
            SELECT holiday_date, holiday_name, holiday_type
            FROM holidays
            WHERE office = %s OR office = 'both'
            ORDER BY holiday_date;
            """,
            (office,)
        ).fetchall()

    return [
        {
            "date": str(row[0]),
            "holiday": row[1],
            "type": row[2]
        }
        for row in rows
    ]


# 3. Prepare a leave request (does NOT save it)
def apply_leave(
    employee_id: str,
    start_date: str,
    end_date: str,
    reason: str
):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        return {"error": "Start date cannot be after end date"}

    with get_connection() as conn:
        employee = conn.execute(
            "SELECT name FROM employees WHERE employee_id = %s",
            (employee_id,)
        ).fetchone()

    if not employee:
        return {"error": "Employee not found"}

    return {
        "confirmation_required": True,
        "employee": employee[0],
        "start_date": start_date,
        "end_date": end_date,
        "reason": reason,
        "message": "Please confirm this leave request in the UI."
    }


# 4. Save only after the employee confirms in the UI
def confirm_leave_request(
    employee_id: str,
    start_date: str,
    end_date: str,
    reason: str
):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        return {"error": "Invalid date range"}

    with get_connection() as conn:
        employee = conn.execute(
            "SELECT employee_id FROM employees WHERE employee_id = %s",
            (employee_id,)
        ).fetchone()

        if not employee:
            return {"error": "Employee not found"}

        row = conn.execute(
            """
            INSERT INTO leave_requests
                (employee_id, start_date, end_date, reason, status)
            VALUES (%s, %s, %s, %s, 'pending')
            RETURNING id;
            """,
            (employee_id, start, end, reason)
        ).fetchone()

    return {
        "request_id": row[0],
        "status": "pending",
        "message": "Leave request submitted for manager approval."
    }
