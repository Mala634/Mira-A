"""
ai_engine/blood/rules.py
---------------------------
Reference ranges for the original blood panel: glucose, haemoglobin,
cholesterol. Used both to label the synthetic training data and to build
the human-readable explanation shown in Remarks, so the two always agree.
"""

GLUCOSE_NORMAL_MAX = 99
GLUCOSE_PREDIABETES_MAX = 125

HEMOGLOBIN_LOW = 12.0
HEMOGLOBIN_HIGH = 17.5

CHOLESTEROL_BORDERLINE_MIN = 200
CHOLESTEROL_HIGH_MIN = 240


def evaluate_flags(glucose: float, hemoglobin: float, cholesterol: float):
    flags = []

    if glucose > GLUCOSE_PREDIABETES_MAX:
        flags.append(("glucose", "high", f"Elevated glucose ({glucose:g} mg/dL) is in the diabetes range."))
    elif glucose > GLUCOSE_NORMAL_MAX:
        flags.append(("glucose", "moderate", f"Borderline glucose ({glucose:g} mg/dL) suggests a prediabetes risk."))

    if hemoglobin < HEMOGLOBIN_LOW:
        flags.append(("hemoglobin", "high", f"Low haemoglobin ({hemoglobin:g} g/dL) suggests possible anaemia."))
    elif hemoglobin > HEMOGLOBIN_HIGH:
        flags.append(("hemoglobin", "moderate", f"High haemoglobin ({hemoglobin:g} g/dL) may indicate polycythaemia or dehydration."))

    if cholesterol >= CHOLESTEROL_HIGH_MIN:
        flags.append(("cholesterol", "high", f"High cholesterol ({cholesterol:g} mg/dL) increases cardiovascular risk."))
    elif cholesterol >= CHOLESTEROL_BORDERLINE_MIN:
        flags.append(("cholesterol", "moderate", f"Borderline-high cholesterol ({cholesterol:g} mg/dL)."))

    return flags


def overall_risk_level(flags) -> str:
    if not flags:
        return "low"
    if len(flags) >= 2:
        return "high"
    return flags[0][1]
