from flask import Blueprint, jsonify

from ..db import get_db

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    cursor = get_db().cursor()
    cursor.execute("SELECT 1")
    cursor.fetchone()
    cursor.close()
    return jsonify(success=True, data={"status": "ok", "database": "connected"})
