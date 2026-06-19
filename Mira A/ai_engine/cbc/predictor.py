"""
ai_engine/cbc/predictor.py
-------------------------------
AI/ML integration point for the CBC panel (platelets / RBC / WBC). Same
external-API-first, local-model-fallback pattern as the blood panel.
"""
import os
import joblib
import requests

from config import Config
from ai_engine.cbc.rules import evaluate_flags, overall_risk_level
from ai_engine.cbc.train_model import train_and_save_model, MODEL_PATH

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
        return "Platelets, RBC and WBC counts are all within the normal range."
    return " ".join(message for _, _, message in flags)


def _call_external_api(platelets, rbc, wbc):
    if not Config.HEALTH_AI_API_URL or not Config.HEALTH_AI_API_KEY:
        return None
    try:
        response = requests.post(
            Config.HEALTH_AI_API_URL,
            json={"panel": "cbc", "platelets": platelets, "rbc": rbc, "wbc": wbc},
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


def generate_remarks(platelets: float, rbc: float, wbc: float) -> dict:
    external_result = _call_external_api(platelets, rbc, wbc)
    if external_result is not None:
        risk_level, remarks = external_result
        return {"risk_level": risk_level, "remarks": remarks, "source": "external-api"}

    model = _get_model()
    risk_level = str(model.predict([[platelets, rbc, wbc]])[0])

    flags = evaluate_flags(platelets, rbc, wbc)
    remarks = f"{risk_level.title()} Risk — {_build_explanation(flags)}"

    return {"risk_level": risk_level, "remarks": remarks, "source": "local-ml-model"}
