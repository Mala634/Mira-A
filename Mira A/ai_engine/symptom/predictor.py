"""
ai_engine/symptom/predictor.py
------------------------------------
AI/ML integration point for the fever/cold/flu symptom checker. Same
external-API-first, local-model-fallback pattern as the other two panels.
"""
import os
import joblib
import requests

from config import Config
from ai_engine.symptom.rules import build_explanation, SEVERITY_MAP
from ai_engine.symptom.train_model import train_and_save_model, MODEL_PATH

_model_cache = None


def _get_model():
    global _model_cache
    if _model_cache is None:
        if not os.path.exists(MODEL_PATH):
            train_and_save_model(MODEL_PATH)
        bundle = joblib.load(MODEL_PATH)
        _model_cache = bundle["model"]
    return _model_cache


def _call_external_api(payload):
    if not Config.HEALTH_AI_API_URL or not Config.HEALTH_AI_API_KEY:
        return None
    try:
        response = requests.post(
            Config.HEALTH_AI_API_URL,
            json={"panel": "symptom", **payload},
            headers={"Authorization": f"Bearer {Config.HEALTH_AI_API_KEY}"},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
        condition = data.get("predicted_condition")
        remarks = data.get("remarks")
        if condition and remarks:
            return condition, remarks
        return None
    except Exception:
        return None


def generate_assessment(temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms) -> dict:
    payload = {
        "temperature": temperature, "cough": cough, "sore_throat": sore_throat,
        "runny_nose": runny_nose, "body_ache": body_ache, "fatigue": fatigue,
        "headache": headache, "days_of_symptoms": days_of_symptoms,
    }

    external_result = _call_external_api(payload)
    if external_result is not None:
        condition, remarks = external_result
        return {
            "predicted_condition": condition, "remarks": remarks,
            "severity": SEVERITY_MAP.get(condition, "unknown"), "source": "external-api",
        }

    model = _get_model()
    features = [[
        temperature, int(cough), int(sore_throat), int(runny_nose),
        int(body_ache), int(fatigue), int(headache), days_of_symptoms,
    ]]
    condition = str(model.predict(features)[0])

    explanation = build_explanation(temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms)
    remarks = f"{condition} — {explanation}"

    return {
        "predicted_condition": condition, "remarks": remarks,
        "severity": SEVERITY_MAP.get(condition, "unknown"), "source": "local-ml-model",
    }
