"""
database/symptoms_repo.py
----------------------------
CRUD for fever / cold / flu symptom-check records.
"""
from datetime import datetime, timezone
from database import get_connection

BOOL_FIELDS = ["cough", "sore_throat", "runny_nose", "body_ache", "fatigue", "headache"]


def _row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    for field in BOOL_FIELDS:
        d[field] = bool(d[field])
    return d


def get_all():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM symptom_checks ORDER BY id DESC").fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]


def get(record_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM symptom_checks WHERE id = ?", (record_id,)).fetchone()
    conn.close()
    return _row_to_dict(row)


def create(data: dict, remarks: str, predicted_condition: str) -> int:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO symptom_checks
            (full_name, date_of_birth, email, temperature, cough, sore_throat,
             runny_nose, body_ache, fatigue, headache, days_of_symptoms,
             remarks, predicted_condition, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"], data["temperature"],
            int(data["cough"]), int(data["sore_throat"]), int(data["runny_nose"]),
            int(data["body_ache"]), int(data["fatigue"]), int(data["headache"]),
            data["days_of_symptoms"], remarks, predicted_condition, now, now,
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update(record_id: int, data: dict, remarks: str, predicted_condition: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    conn.execute(
        """
        UPDATE symptom_checks
        SET full_name = ?, date_of_birth = ?, email = ?, temperature = ?, cough = ?,
            sore_throat = ?, runny_nose = ?, body_ache = ?, fatigue = ?, headache = ?,
            days_of_symptoms = ?, remarks = ?, predicted_condition = ?, updated_at = ?
        WHERE id = ?
        """,
        (
            data["full_name"], data["date_of_birth"], data["email"], data["temperature"],
            int(data["cough"]), int(data["sore_throat"]), int(data["runny_nose"]),
            int(data["body_ache"]), int(data["fatigue"]), int(data["headache"]),
            data["days_of_symptoms"], remarks, predicted_condition, now, record_id,
        ),
    )
    conn.commit()
    conn.close()


def delete(record_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM symptom_checks WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()


def count() -> int:
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) FROM symptom_checks").fetchone()[0]
    conn.close()
    return n


def condition_distribution() -> dict:
    conn = get_connection()
    rows = conn.execute(
        "SELECT predicted_condition, COUNT(*) as n FROM symptom_checks GROUP BY predicted_condition"
    ).fetchall()
    conn.close()
    return {row["predicted_condition"]: row["n"] for row in rows}
