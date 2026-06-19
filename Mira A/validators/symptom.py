"""
validators/symptom.py
------------------------
Validation for the fever / cold / flu symptom checker.
Temperature is collected in Fahrenheit.
"""
from validators.common import (
    validate_full_name, validate_date_of_birth, validate_email,
    validate_numeric, validate_integer, parse_bool,
)


def validate_symptom_data(data):
    errors = {}

    full_name = validate_full_name(data.get("full_name"), errors)
    dob_raw = validate_date_of_birth(data.get("date_of_birth"), errors)
    email = validate_email(data.get("email"), errors)

    temperature = validate_numeric(data, "temperature", "Temperature", 90.0, 110.0, errors)
    days_of_symptoms = validate_integer(data, "days_of_symptoms", "Days of symptoms", 0, 60, errors)

    cleaned = {
        "full_name": full_name,
        "date_of_birth": dob_raw,
        "email": email,
        "temperature": temperature,
        "days_of_symptoms": days_of_symptoms,
        "cough": parse_bool(data, "cough"),
        "sore_throat": parse_bool(data, "sore_throat"),
        "runny_nose": parse_bool(data, "runny_nose"),
        "body_ache": parse_bool(data, "body_ache"),
        "fatigue": parse_bool(data, "fatigue"),
        "headache": parse_bool(data, "headache"),
    }
    return errors, cleaned
