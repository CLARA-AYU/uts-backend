import os
import logging
from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.utils.error_handlers import register_error_handlers
from app.models.lahan_model import db
from app.routes.lahan_routes import lahan_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.mongo_log_routes import mongo_bp, db as mongo_db

def configure_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/app_error.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)

    app.register_blueprint(lahan_bp)
    app.register_blueprint(mongo_bp)  
    
    register_error_handlers(app, mongo_db)
    register_error_handlers(app)


    with app.app_context():
        db.create_all()  

    return app