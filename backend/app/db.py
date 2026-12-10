import mysql.connector
from flask import current_app, g


class DatabaseUnavailable(Exception):
    """Raised when we cannot connect to MySQL."""


def get_db():
    """Return one MySQL connection for the current request."""
    if "db" not in g:
        config = current_app.config
        try:
            g.db = mysql.connector.connect(
                host=config["DB_HOST"],
                port=config["DB_PORT"],
                user=config["DB_USER"],
                password=config["DB_PASSWORD"],
                database=config["DB_NAME"],
                autocommit=True,
                connection_timeout=5,
            )
        except mysql.connector.Error as error:
            raise DatabaseUnavailable(str(error)) from error
    return g.db


def close_db(_exception=None):
    """Close the connection when the request ends."""
    db = g.pop("db", None)
    if db is not None:
        db.close()
