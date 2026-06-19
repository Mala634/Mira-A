"""
validators/cbc.py
--------------------
Validation for the CBC (Complete Blood Count) panel: platelets, RBC, WBC.

Reference units used throughout the app:
  platelets - cells per microlitre (µL),       normal ~150,000-450,000
  rbc       - million cells per microlitre,     normal ~4.0-5.9
  wbc       - cells per microlitre,             normal ~4,000-11,000
"""
from validators.common import (
    validate_full_name, validate_date_of_birth, validate_email, validate_numeric,
)


def validate_cbc_data(data):
    errors = {}

    full_name = validate_full_name(data.get("full_name"), errors)
    dob_raw = validate_date_of_birth(data.get("date_of_birth"), errors)
    email = validate_email(data.get("email"), errors)

    platelets = validate_numeric(data, "platelets", "Platelets", 5000, 1500000, errors)
    rbc = validate_numeric(data, "rbc", "RBC count", 1.0, 9.0, errors)
    wbc = validate_numeric(data, "wbc", "WBC count", 500, 50000, errors)

    cleaned = {
        "full_name": full_name,
        "date_of_birth": dob_raw,
        "email": email,
        "platelets": platelets,
        "rbc": rbc,
        "wbc": wbc,
    }
    return errors, cleaned
