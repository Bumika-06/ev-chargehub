from flask import Flask
from flask_cors import CORS

from .config import Config
from .db import close_db
from .errors import register_error_handlers
from .routes.health import health_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Allow only our React app to call the API from a browser.
    CORS(app, resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}})

    app.teardown_appcontext(close_db)
    register_error_handlers(app)
    app.register_blueprint(health_bp, url_prefix="/api")

    return app