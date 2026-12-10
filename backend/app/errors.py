from flask import jsonify
from werkzeug.exceptions import HTTPException

from .db import DatabaseUnavailable


class ApiError(Exception):
    """An expected error that we want to send to the client."""

    def __init__(self, code, message, status, details=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status
        self.details = details


def error_response(code, message, status, details=None):
    error = {"code": code, "message": message}
    if details:
        error["details"] = details
    return jsonify(success=False, error=error), status


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def api_error(error):
        return error_response(error.code, error.message, error.status, error.details)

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
