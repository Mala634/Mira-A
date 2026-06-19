"""
routes/symptoms.py
---------------------
Blueprint for the fever / cold / flu symptom checker: HTML CRUD pages plus
a parallel JSON REST API.
"""
from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from database import symptoms_repo as repo
from validators.symptom import validate_symptom_data
from ai_engine.symptom.predictor import generate_assessment
from ai_engine.symptom.rules import SEVERITY_MAP

bp = Blueprint("symptoms", __name__, url_prefix="/symptoms")
api_bp = Blueprint("symptoms_api", __name__, url_prefix="/api/symptoms")


def _predict(cleaned):
    return generate_assessment(
        cleaned["temperature"], cleaned["cough"], cleaned["sore_throat"],
        cleaned["runny_nose"], cleaned["body_ache"], cleaned["fatigue"],
        cleaned["headache"], cleaned["days_of_symptoms"],
    )


def _with_severity(records):
    for r in records:
        r["severity"] = SEVERITY_MAP.get(r.get("predicted_condition"), "unknown")
    return records


@bp.route("/")
def index():
    return render_template("symptoms/index.html", records=_with_severity(repo.get_all()))


@bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        errors, cleaned = validate_symptom_data(request.form)
        if errors:
            return render_template("symptoms/form.html", errors=errors, form=request.form,
                                    mode="add", record_id=None, today=date.today().isoformat())

        prediction = _predict(cleaned)
        repo.create(cleaned, prediction["remarks"], prediction["predicted_condition"])
        flash("Symptom check recorded successfully.", "success")
        return redirect(url_for("symptoms.index"))

    return render_template("symptoms/form.html", errors={}, form={}, mode="add",
                            record_id=None, today=date.today().isoformat())


@bp.route("/<int:record_id>/edit", methods=["GET", "POST"])
def edit(record_id):
    record = repo.get(record_id)
    if not record:
        flash("Symptom check record not found.", "danger")
        return redirect(url_for("symptoms.index"))

    if request.method == "POST":
        errors, cleaned = validate_symptom_data(request.form)
        if errors:
            return render_template("symptoms/form.html", errors=errors, form=request.form,
                                    mode="edit", record_id=record_id, today=date.today().isoformat())

        prediction = _predict(cleaned)
        repo.update(record_id, cleaned, prediction["remarks"], prediction["predicted_condition"])
        flash("Symptom check updated successfully.", "success")
        return redirect(url_for("symptoms.index"))

    return render_template("symptoms/form.html", errors={}, form=record, mode="edit",
                            record_id=record_id, today=date.today().isoformat())


@bp.route("/<int:record_id>/delete", methods=["POST"])
def delete(record_id):
    if not repo.get(record_id):
        flash("Symptom check record not found.", "danger")
    else:
        repo.delete(record_id)
        flash("Symptom check record deleted.", "info")
    return redirect(url_for("symptoms.index"))


# ---- JSON REST API ----

@api_bp.route("", methods=["GET"])
def api_list():
    return jsonify(_with_severity(repo.get_all()))


@api_bp.route("/<int:record_id>", methods=["GET"])
def api_get(record_id):
    record = repo.get(record_id)
    if not record:
        return jsonify({"error": "Not found"}), 404
    record["severity"] = SEVERITY_MAP.get(record.get("predicted_condition"), "unknown")
    return jsonify(record)


@api_bp.route("", methods=["POST"])
def api_create():
    data = request.get_json(silent=True) or {}
    errors, cleaned = validate_symptom_data(data)
    if errors:
        return jsonify({"errors": errors}), 400
    prediction = _predict(cleaned)
    new_id = repo.create(cleaned, prediction["remarks"], prediction["predicted_condition"])
    return jsonify(repo.get(new_id)), 201


@api_bp.route("/<int:record_id>", methods=["PUT"])
def api_update(record_id):
    if not repo.get(record_id):
        return jsonify({"error": "Not found"}), 404
    data = request.get_json(silent=True) or {}
    errors, cleaned = validate_symptom_data(data)
    if errors:
        return jsonify({"errors": errors}), 400
    prediction = _predict(cleaned)
    repo.update(record_id, cleaned, prediction["remarks"], prediction["predicted_condition"])
    return jsonify(repo.get(record_id))


@api_bp.route("/<int:record_id>", methods=["DELETE"])
def api_delete(record_id):
    if not repo.get(record_id):
        return jsonify({"error": "Not found"}), 404
    repo.delete(record_id)
    return jsonify({"status": "deleted"})
