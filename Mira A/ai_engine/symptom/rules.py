"""
ai_engine/symptom/rules.py
-------------------------------
Rule-based logic for the fever / cold / flu symptom checker. Used both to
label the synthetic training data for the classifier and to build the
plain-English explanation shown in Remarks.

This is a simplified triage heuristic for a coding assessment, not a
diagnostic tool.
"""

FEVER_THRESHOLD_F = 100.4

CONDITIONS = ["Healthy", "Common Cold", "Fever - Monitor", "Influenza (Flu)"]

# Used by templates to colour-code the result consistently with the other
# two panels' low/moderate/high risk badges.
SEVERITY_MAP = {
    "Healthy": "low",
    "Common Cold": "moderate",
    "Fever - Monitor": "moderate",
    "Influenza (Flu)": "high",
}


def classify(temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms):
    has_fever = temperature >= FEVER_THRESHOLD_F
    other_symptoms = [cough, sore_throat, runny_nose, body_ache, fatigue, headache]
    symptom_count = sum(bool(s) for s in other_symptoms)

    flu_pattern = has_fever and body_ache and (cough or fatigue) and days_of_symptoms >= 2
    cold_pattern = (not has_fever) and (sore_throat or runny_nose) and symptom_count >= 1

    if flu_pattern:
        return "Influenza (Flu)"
    if has_fever:
        return "Fever - Monitor"
    if cold_pattern:
        return "Common Cold"
    if symptom_count == 0:
        return "Healthy"
    return "Common Cold"


def build_explanation(temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms):
    parts = []

    if temperature >= FEVER_THRESHOLD_F:
        parts.append(f"Temperature of {temperature:g}°F indicates fever.")
    else:
        parts.append(f"Temperature of {temperature:g}°F is within the normal range.")

    symptom_labels = {
        "cough": cough, "sore throat": sore_throat, "runny nose": runny_nose,
        "body ache": body_ache, "fatigue": fatigue, "headache": headache,
    }
    reported = [name for name, present in symptom_labels.items() if present]
    if reported:
        parts.append("Reported symptoms: " + ", ".join(reported) + ".")
    else:
        parts.append("No additional symptoms reported.")

    if days_of_symptoms:
        unit = "day" if days_of_symptoms == 1 else "days"
        parts.append(f"Ongoing for {days_of_symptoms} {unit}.")

    return " ".join(parts)
