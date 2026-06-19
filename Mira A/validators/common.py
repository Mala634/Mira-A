"""
validators/common.py
-----------------------
Validation helpers shared by every form in the app (full name, date of
birth, email, and numeric-range checks). Kept in one place so the same
rule can't drift between the blood panel, CBC panel and symptom checker.
"""
import re
from datetime import date, datetime

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
NAME_REGEX = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,79}$")


def validate_full_name(value, errors, field="full_name"):
    full_name = str(value or "").strip()
    if not full_name:
        errors[field] = "Full name is required."
    elif not NAME_REGEX.match(full_name):
        errors[field] = "Full name should contain only letters, spaces, hyphens or apostrophes (2-80 characters)."
    return full_name


def validate_date_of_birth(value, errors, field="date_of_birth"):
    dob_raw = str(value or "").strip()
    if not dob_raw:
        errors[field] = "Date of birth is required."
        return dob_raw
    try:
        dob = datetime.strptime(dob_raw, "%Y-%m-%d").date()
        if dob > date.today():
            errors[field] = "Date of birth cannot be in the future."
        elif (date.today() - dob).days > 120 * 365:
            errors[field] = "Please enter a valid date of birth."
    except ValueError:
        errors[field] = "Date of birth must be a valid date (YYYY-MM-DD)."
    return dob_raw


def validate_email(value, errors, field="email"):
    email = str(value or "").strip()
    if not email:
        errors[field] = "Email address is required."
    elif not EMAIL_REGEX.match(email):
        errors[field] = "Enter a valid email address."
    return email


def validate_numeric(data, field, label, min_v, max_v, errors):
    raw = data.get(field)
    if raw is None or str(raw).strip() == "":
        errors[field] = f"{label} is required."
        return None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        errors[field] = f"{label} must be a numeric value."
        return None
    if not (min_v <= value <= max_v):
        errors[field] = f"{label} should be between {min_v} and {max_v}."
        return None
    return value


def validate_integer(data, field, label, min_v, max_v, errors):
    raw = data.get(field)
    if raw is None or str(raw).strip() == "":
        errors[field] = f"{label} is required."
        return None
    try:
        value = int(float(raw))
    except (TypeError, ValueError):
        errors[field] = f"{label} must be a whole number."
        return None
    if not (min_v <= value <= max_v):
        errors[field] = f"{label} should be between {min_v} and {max_v}."
        return None
    return value


def parse_bool(data, field):
    """Accepts HTML checkbox values ('on'/missing), JSON booleans, or 0/1."""
    raw = data.get(field, False)
    if isinstance(raw, bool):
        return raw
    if raw is None:
        return False
    return str(raw).strip().lower() in ("on", "true", "1", "yes")
