"""
ai_engine/cbc/rules.py
--------------------------
Reference ranges for a Complete Blood Count (CBC) panel: platelets, red
blood cells (RBC) and white blood cells (WBC). As with the blood panel,
these drive both the synthetic training labels and the plain-English
explanation in Remarks.

Units (consistent with the form and validators/cbc.py):
  platelets - cells per microlitre (µL)
  rbc       - million cells per microlitre
  wbc       - cells per microlitre

NOTE: simplified general-population ranges for an assessment task, not
medical advice; real CBC interpretation also depends on age and sex.
"""

PLATELETS_LOW = 150000
PLATELETS_HIGH = 450000

RBC_LOW = 4.2
RBC_HIGH = 5.9

WBC_LOW = 4000
WBC_HIGH = 11000


def evaluate_flags(platelets: float, rbc: float, wbc: float):
    flags = []

    if platelets < PLATELETS_LOW:
        flags.append(("platelets", "high", f"Low platelet count ({platelets:,.0f}/µL) suggests thrombocytopenia risk."))
    elif platelets > PLATELETS_HIGH:
        flags.append(("platelets", "moderate", f"High platelet count ({platelets:,.0f}/µL) suggests thrombocytosis risk."))

    if rbc < RBC_LOW:
        flags.append(("rbc", "high", f"Low RBC count ({rbc:g} million/µL) suggests possible anaemia."))
    elif rbc > RBC_HIGH:
        flags.append(("rbc", "moderate", f"High RBC count ({rbc:g} million/µL) suggests possible polycythaemia."))

    if wbc < WBC_LOW:
        flags.append(("wbc", "high", f"Low WBC count ({wbc:,.0f}/µL) suggests leukopenia and a weakened immune response."))
    elif wbc > WBC_HIGH:
        flags.append(("wbc", "moderate", f"High WBC count ({wbc:,.0f}/µL) suggests leukocytosis, often linked to infection or inflammation."))

    return flags


def overall_risk_level(flags) -> str:
    if not flags:
        return "low"
    if len(flags) >= 2:
        return "high"
    return flags[0][1]
