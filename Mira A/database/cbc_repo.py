"""
database/cbc_repo.py
----------------------
CRUD for CBC (Complete Blood Count) panel records: platelets, RBC, WBC.
"""
from datetime import datetime, timezone
from database import get_connection


def _row_to_dict(row):
    return dict(row) if row is not None else None


def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM cbc_records ORDER BY id DESC").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get(record_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM cbc_records WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


def create(data: dict, remarks: str, risk_level: str) -> int:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO cbc_records
            (full_name, date_of_birth, email, platelets, rbc, wbc,
             remarks, risk_level, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"],
            data["platelets"], data["rbc"], data["wbc"],
            remarks, risk_level, now, now,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update(record_id: int, data: dict, remarks: str, risk_level: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    conn.execute(
        """
        UPDATE cbc_records
        SET full_name = ?, date_of_birth = ?, email = ?, platelets = ?,
            rbc = ?, wbc = ?, remarks = ?, risk_level = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"],
            data["platelets"], data["rbc"], data["wbc"],
            remarks, risk_level, now, record_id,
        ),
    )
    conn.commit()
    conn.close()


def delete(record_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM cbc_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()


def count() -> int:
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) FROM cbc_records").fetchone()[0]
    conn.close()
    return n


def risk_distribution() -> dict:
    conn = get_connection()
    rows = conn.execute(
        "SELECT risk_level, COUNT(*) as n FROM cbc_records GROUP BY risk_level"
    ).fetchall()
    conn.close()
    return {row["risk_level"]: row["n"] for row in rows}


def averages() -> dict:
    conn = get_connection()
    row = conn.execute(
        "SELECT AVG(platelets) AS platelets, AVG(rbc) AS rbc, AVG(wbc) AS wbc FROM cbc_records"
    ).fetchone()
    conn.close()
    return _row_to_dict(row) or {}
