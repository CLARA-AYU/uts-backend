import logging
from datetime import datetime, timezone
from flask import jsonify, request
from werkzeug.exceptions import HTTPException

logger = logging.getLogger("backend_error_logger")


def register_error_handlers(app, mongo_db=None):
    @app.errorhandler(400)
    def bad_request_handler(_error):
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": getattr(_error, "description", "Permintaan tidak valid atau format JSON rusak"),
        }), 400

    @app.errorhandler(404)
    def not_found_handler(_error):
        return jsonify({
            "status": "error",
            "code": 404,
            "message": f"Endpoint URI '{request.path}' tidak ditemukan pada server",
        }), 404

    @app.errorhandler(405)
    def method_not_allowed_handler(_error):
        return jsonify({
            "status": "error",
            "code": 405,
            "message": f"Metode HTTP '{request.method}' tidak diizinkan untuk endpoint '{request.path}'",
        }), 405

    @app.errorhandler(Exception)
    def unhandled_exception_handler(error):
        if isinstance(error, HTTPException):
            return jsonify({
                "status": "error",
                "code": error.code,
                "message": error.description,
            }), error.code

        logger.exception(f"Unhandled Server Error pada {request.method} {request.path}: {str(error)}")

        if mongo_db is not None:
            try:
                mongo_db.system_error_logs.insert_one({
                    "timestamp": datetime.now(timezone.utc),
                    "method": request.method,
                    "path": request.path,
                    "error_type": type(error).__name__,
                    "error_message": str(error),
                })
            except Exception as mongo_err:
                logger.warning(f"Gagal menyimpan log error ke MongoDB: {mongo_err}")

        return jsonify({
            "status": "error",
            "code": 500,
            "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator.",
        }), 500