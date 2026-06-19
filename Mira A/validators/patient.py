"""
validators/patient.py
------------------------
Validation for the blood panel: glucose, haemoglobin, cholesterol.
"""
from validators.common import (
    validate_full_name, validate_date_of_birth, validate_email, validate_numeric,
)

NUMERIC_RANGES = {
    "glucose": (20, 600, "Glucose"),
    "hemoglobin": (2, 25, "Haemoglobin"),
    "cholesterol": (50, 600, "Cholesterol"),
}


def validate_patient_data(data):
    errors = {}

    full_name = validate_full_name(data.get("full_name"), errors)
    dob_raw = validate_date_of_birth(data.get("date_of_birth"), errors)
    email = validate_email(data.get("email"), errors)

    glucose = validate_numeric(data, "glucose", "Glucose", 20, 600, errors)
    hemoglobin = validate_numeric(data, "hemoglobin", "Haemoglobin", 2, 25, errors)
    cholesterol = validate_numeric(data, "cholesterol", "Cholesterol", 50, 600, errors)

    cleaned = {
        "full_name": full_name,
        "date_of_birth": dob_raw,
        "email": email,
        "glucose": glucose,
        "hemoglobin": hemoglobin,
        "cholesterol": cholesterol,
    }
    return errors, cleaned
