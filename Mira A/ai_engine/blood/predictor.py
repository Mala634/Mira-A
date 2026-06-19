"""
ai_engine/blood/predictor.py
--------------------------------
AI/ML integration point for the blood panel. Tries an external Health/AI
API first (if HEALTH_AI_API_URL + HEALTH_AI_API_KEY are configured),
otherwise falls back to the locally trained RandomForestClassifier and a
rule-based explanation.
"""
import os
import joblib
import requests

from config import Config
from ai_engine.blood.rules import evaluate_flags, overall_risk_level
from ai_engine.blood.train_model import train_and_save_model, MODEL_PATH

_model_cache = None


def _get_model():
    global _model_cache
    if _model_cache is None:
        if not os.path.exists(MODEL_PATH):
            train_and_save_model(MODEL_PATH)
        bundle = joblib.load(MODEL_PATH)
        _model_cache = bundle["model"]
    return _model_cache


def _build_explanation(flags):
    if not flags:
        return "All parameters (glucose, haemoglobin, cholesterol) are within the normal range."
    return " ".join(message for _, _, message in flags)


def _call_external_api(glucose, hemoglobin, cholesterol):
    if not Config.HEALTH_AI_API_URL or not Config.HEALTH_AI_API_KEY:
        return None
    try:
        response = requests.post(
            Config.HEALTH_AI_API_URL,
            json={"panel": "blood", "glucose": glucose, "hemoglobin": hemoglobin, "cholesterol": cholesterol},
            headers={"Authorization": f"Bearer {Config.HEALTH_AI_API_KEY}"},
            timeout=5,
        )
        response.raise_for_status()
        payload = response.json()
        risk_level = payload.get("risk_level")
        remarks = payload.get("remarks")
        if risk_level and remarks:
            return risk_level, remarks
        return None
    except Exception:
        return None


def generate_remarks(glucose: float, hemoglobin: float, cholesterol: float) -> dict:
    external_result = _call_external_api(glucose, hemoglobin, cholesterol)
    if external_result is not None:
        risk_level, remarks = external_result
        return {"risk_level": risk_level, "remarks": remarks, "source": "external-api"}

    model = _get_model()
    risk_level = str(model.predict([[glucose, hemoglobin, cholesterol]])[0])

    flags = evaluate_flags(glucose, hemoglobin, cholesterol)
    remarks = f"{risk_level.title()} Risk — {_build_explanation(flags)}"

    return {"risk_level": risk_level, "remarks": remarks, "source": "local-ml-model"}
