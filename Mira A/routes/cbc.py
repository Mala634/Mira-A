"""
routes/cbc.py
----------------
Blueprint for the CBC panel (platelets / RBC / WBC): HTML CRUD pages plus
a parallel JSON REST API. Mirrors routes/patients.py.
"""
from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify

from database import cbc_repo as repo
from validators.cbc import validate_cbc_data
from ai_engine.cbc.predictor import generate_remarks

bp = Blueprint("cbc", __name__, url_prefix="/cbc")
api_bp = Blueprint("cbc_api", __name__, url_prefix="/api/cbc")


@bp.route("/")
def index():
    return render_template("cbc/index.html", records=repo.get_all())


@bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        errors, cleaned = validate_cbc_data(request.form)
        if errors:
            return render_template("cbc/form.html", errors=errors, form=request.form,
                                    mode="add", record_id=None, today=date.today().isoformat())

        prediction = generate_remarks(cleaned["platelets"], cleaned["rbc"], cleaned["wbc"])
        repo.create(cleaned, prediction["remarks"], prediction["risk_level"])
        flash("CBC record created successfully.", "success")
        return redirect(url_for("cbc.index"))

    return render_template("cbc/form.html", errors={}, form={}, mode="add",
                            record_id=None, today=date.today().isoformat())


@bp.route("/<int:record_id>/edit", methods=["GET", "POST"])
def edit(record_id):
    record = repo.get(record_id)
    if not record:
        flash("CBC record not found.", "danger")
        return redirect(url_for("cbc.index"))

    if request.method == "POST":
        errors, cleaned = validate_cbc_data(request.form)
        if errors:
            return render_template("cbc/form.html", errors=errors, form=request.form,
                                    mode="edit", record_id=record_id, today=date.today().isoformat())

        prediction = generate_remarks(cleaned["platelets"], cleaned["rbc"], cleaned["wbc"])
        repo.update(record_id, cleaned, prediction["remarks"], prediction["risk_level"])
        flash("CBC record updated successfully.", "success")
        return redirect(url_for("cbc.index"))

    return render_template("cbc/form.html", errors={}, form=record, mode="edit",
                            record_id=record_id, today=date.today().isoformat())


@bp.route("/<int:record_id>/delete", methods=["POST"])
def delete(record_id):
    if not repo.get(record_id):
        flash("CBC record not found.", "danger")
    else:
        repo.delete(record_id)
        flash("CBC record deleted.", "info")
    return redirect(url_for("cbc.index"))


# ---- JSON REST API ----

@api_bp.route("", methods=["GET"])
def api_list():
    return jsonify(repo.get_all())


@api_bp.route("/<int:record_id>", methods=["GET"])
def api_get(record_id):
    record = repo.get(record_id)
    if not record:
        return jsonify({"error": "Not found"}), 404
    return jsonify(record)


@api_bp.route("", methods=["POST"])
def api_create():
    data = request.get_json(silent=True) or {}
    errors, cleaned = validate_cbc_data(data)
    if errors:
        return jsonify({"errors": errors}), 400
    prediction = generate_remarks(cleaned["platelets"], cleaned["rbc"], cleaned["wbc"])
    new_id = repo.create(cleaned, prediction["remarks"], prediction["risk_level"])
    return jsonify(repo.get(new_id)), 201


@api_bp.route("/<int:record_id>", methods=["PUT"])
def api_update(record_id):
    if not repo.get(record_id):
        return jsonify({"error": "Not found"}), 404
    data = request.get_json(silent=True) or {}
    errors, cleaned = validate_cbc_data(data)
    if errors:
        return jsonify({"errors": errors}), 400
    prediction = generate_remarks(cleaned["platelets"], cleaned["rbc"], cleaned["wbc"])
    repo.update(record_id, cleaned, prediction["remarks"], prediction["risk_level"])
    return jsonify(repo.get(record_id))


@api_bp.route("/<int:record_id>", methods=["DELETE"])
def api_delete(record_id):
    if not repo.get(record_id):
        return jsonify({"error": "Not found"}), 404
    repo.delete(record_id)
    return jsonify({"status": "deleted"})
