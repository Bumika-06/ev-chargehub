from flask import Flask
from flask_cors import CORS

from .config import Config
from .db import close_db
from .errors import register_error_handlers
from .routes.admin_stations import admin_stations_bp
from .routes.admin_users import admin_users_bp
from .routes.auth import auth_bp
from .routes.bookings import bookings_bp
from .routes.sessions import sessions_bp
from .routes.health import health_bp
from .routes.stations import stations_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    if len(app.config["SECRET_KEY"]) < 32:
        raise RuntimeError("Set SECRET_KEY (32+ characters) in backend/.env")

    # Allow only our React app to call the API from a browser.
    CORS(app, resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}})

    app.teardown_appcontext(close_db)
    register_error_handlers(app)
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_users_bp, url_prefix="/api/admin")
    app.register_blueprint(stations_bp, url_prefix="/api")
    app.register_blueprint(bookings_bp, url_prefix="/api")
    app.register_blueprint(sessions_bp, url_prefix="/api")
    app.register_blueprint(admin_stations_bp, url_prefix="/api/admin")

    return app
