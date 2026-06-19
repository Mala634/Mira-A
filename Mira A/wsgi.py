"""
wsgi.py
-------
WSGI entry point for production servers (Gunicorn, uWSGI, etc.).

Usage:
    gunicorn wsgi:app
    gunicorn wsgi:app --workers 4 --bind 0.0.0.0:8000

The `app` object is the Flask application instance created by the
factory in app.py. Gunicorn calls this file automatically when you point
it at `wsgi:app`.
"""
from app import app  # noqa: F401  (re-exported for WSGI servers)

if __name__ == "__main__":
    # Allows running directly for a quick sanity-check; use Gunicorn in prod.
    app.run()
