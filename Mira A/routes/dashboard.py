"""
routes/dashboard.py
----------------------
Aggregate overview across all three panels: total record counts, risk/
condition distributions (for charts), parameter averages, and the most
recent activity. Also exposes the same data as JSON for external/API use.
"""
from flask import Blueprint, render_template, jsonify

from database import patients_repo, cbc_repo, symptoms_repo
from ai_engine.symptom.rules import SEVERITY_MAP

bp = Blueprint("dashboard", __name__)
api_bp = Blueprint("dashboard_api", __name__, url_prefix="/api/dashboard")


def _symptom_severity_distribution():
    """Roll the four symptom conditions up into low/moderate/high counts,
    so all three panels can share one consistent risk-distribution chart shape."""
    dist = {"low": 0, "moderate": 0, "high": 0}
    for condition, n in symptoms_repo.condition_distribution().items():
        dist[SEVERITY_MAP.get(condition, "low")] = dist.get(SEVERITY_MAP.get(condition, "low"), 0) + n
    return dist


def build_stats():
    blood_dist = patients_repo.risk_distribution()
    cbc_dist = cbc_repo.risk_distribution()
    symptom_dist = symptoms_repo.condition_distribution()
    symptom_severity = _symptom_severity_distribution()

    return {
        "totals": {
            "patients": patients_repo.count(),
            "cbc": cbc_repo.count(),
            "symptoms": symptoms_repo.count(),
        },
        "blood": {
            "risk_distribution": blood_dist,
            "averages": patients_repo.averages(),
        },
        "cbc": {
            "risk_distribution": cbc_dist,
            "averages": cbc_repo.averages(),
        },
        "symptom": {
            "condition_distribution": symptom_dist,
            "severity_distribution": symptom_severity,
        },
        "combined_risk_distribution": {
            "low": blood_dist.get("low", 0) + cbc_dist.get("low", 0) + symptom_severity.get("low", 0),
            "moderate": blood_dist.get("moderate", 0) + cbc_dist.get("moderate", 0) + symptom_severity.get("moderate", 0),
            "high": blood_dist.get("high", 0) + cbc_dist.get("high", 0) + symptom_severity.get("high", 0),
        },
        "recent": {
            "patients": patients_repo.get_all()[:5],
            "cbc": cbc_repo.get_all()[:5],
            "symptoms": symptoms_repo.get_all()[:5],
        },
    }


@bp.route("/")
def index():
    stats = build_stats()
    total_records = stats["totals"]["patients"] + stats["totals"]["cbc"] + stats["totals"]["symptoms"]
    return render_template("dashboard/index.html", stats=stats, total_records=total_records)


@api_bp.route("/stats", methods=["GET"])
def api_stats():
    return jsonify(build_stats())
