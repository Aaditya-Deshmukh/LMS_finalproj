import secrets
import weakref
from queue import LifoQueue

from flask import Flask, abort, render_template, request, session
from .db import Error, InterfaceError

from config import settings
from . import db, catalog, loans, dashboard


def create_app(overrides=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.update(settings())
    if overrides:
        app.config.update(overrides)
    if not app.secret_key:
        raise RuntimeError("Set SECRET_KEY in .env before starting Flask.")
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      MAX_CONTENT_LENGTH=64 * 1024)
    idle_jdbc = LifoQueue(maxsize=1)
    app.extensions["jdbc_idle"] = idle_jdbc
    weakref.finalize(app, db.close_idle, idle_jdbc)
    app.teardown_appcontext(db.close)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(catalog.bp)
    app.register_blueprint(loans.bp)

    @app.context_processor
    def csrf_context():
        if "_csrf" not in session:
            session["_csrf"] = secrets.token_urlsafe(32)
        return {"csrf_token": session["_csrf"]}

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            expected = session.get("_csrf")
            supplied = request.form.get("_csrf", "")
            if not expected or not secrets.compare_digest(expected.encode(), supplied.encode()):
                abort(400, description="The form session expired. Reload the page and try again.")

    @app.errorhandler(Error)
    def database_error(error):
        app.logger.warning("MySQL operation failed (code %s)", error.errno)
        if error.errno == 2000:
            return render_template("error.html", title="JDBC unavailable",
                                   message="Check that Java is installed and that the JDBC code is compiled."), 503
        if isinstance(error, InterfaceError) or error.errno in {1044, 1045, 1049, 2002, 2003, 2005, 2006, 2013}:
            return render_template("error.html", title="Database unavailable",
                                   message="Check that MySQL is running and verify the database settings in .env."), 503
        return internal_error(error)

    @app.errorhandler(400)
    @app.errorhandler(404)
    def request_error(error):
        return render_template("error.html", title=error.name, message=error.description), error.code

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("error.html", title="Something went wrong",
                               message="Try again. If the problem persists, check the application log."), 500

    return app
