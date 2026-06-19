"""
app.py
-------
Flask application factory. Registers the dashboard plus the three panel
blueprints (each contributing both HTML pages and a JSON REST API).

Run directly for local development:
    python app.py
For production, point a WSGI server at wsgi:app (see wsgi.py / Procfile).
"""
from flask import Flask

from config import Config
import database


def create_app():
    app = Flask(__name__)
    app.secret_key = Config.SECRET_KEY

    database.init_db()

    from routes.dashboard import bp as dashboard_bp, api_bp as dashboard_api_bp
    from routes.patients import bp as patients_bp, api_bp as patients_api_bp
    from routes.cbc import bp as cbc_bp, api_bp as cbc_api_bp
    from routes.symptoms import bp as symptoms_bp, api_bp as symptoms_api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(dashboard_api_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(patients_api_bp)
    app.register_blueprint(cbc_bp)
    app.register_blueprint(cbc_api_bp)
    app.register_blueprint(symptoms_bp)
    app.register_blueprint(symptoms_api_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
