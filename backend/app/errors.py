from flask import jsonify
from werkzeug.exceptions import HTTPException

from .db import DatabaseUnavailable


def error_response(code, message, status):
    return jsonify(success=False, error={"code": code, "message": message}), status


def register_error_handlers(app):
    @app.errorhandler(DatabaseUnavailable)
    def database_unavailable(error):
        # The real reason goes to the terminal, not to the user.
        app.logger.error("Database connection failed: %s", error)
        return error_response(
            "DATABASE_UNAVAILABLE", "The database is not available.", 503
        )

    @app.errorhandler(HTTPException)
    def http_error(error):
        code = error.name.upper().replace(" ", "_")
        return error_response(code, error.description, error.code)

    @app.errorhandler(Exception)
    def unexpected_error(error):
        app.logger.exception("Unexpected error")
        return error_response(
            "INTERNAL_SERVER_ERROR", "Something went wrong on the server.", 500
        )