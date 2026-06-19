"""
database/patients_repo.py
---------------------------
CRUD for the blood-panel patient records (glucose / haemoglobin / cholesterol).
"""
from datetime import datetime, timezone
from database import get_connection


def _row_to_dict(row):
    return dict(row) if row is not None else None


def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get(patient_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


def create(data: dict, remarks: str, risk_level: str) -> int:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO patients
            (full_name, date_of_birth, email, glucose, hemoglobin, cholesterol,
             remarks, risk_level, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"],
            data["glucose"], data["hemoglobin"], data["cholesterol"],
            remarks, risk_level, now, now,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update(patient_id: int, data: dict, remarks: str, risk_level: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    conn.execute(
        """
        UPDATE patients
        SET full_name = ?, date_of_birth = ?, email = ?, glucose = ?,
            hemoglobin = ?, cholesterol = ?, remarks = ?, risk_level = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"],
            data["glucose"], data["hemoglobin"], data["cholesterol"],
            remarks, risk_level, now, patient_id,
        ),
    )
    conn.commit()
    conn.close()


def delete(patient_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()


def count() -> int:
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
    conn.close()
    return n


def risk_distribution() -> dict:
    conn = get_connection()
    rows = conn.execute(
        "SELECT risk_level, COUNT(*) as n FROM patients GROUP BY risk_level"
    ).fetchall()
    conn.close()
    return {row["risk_level"]: row["n"] for row in rows}


def averages() -> dict:
    conn = get_connection()
    row = conn.execute(
        "SELECT AVG(glucose) AS glucose, AVG(hemoglobin) AS hemoglobin, AVG(cholesterol) AS cholesterol FROM patients"
    ).fetchone()
    conn.close()
    return _row_to_dict(row) or {}
