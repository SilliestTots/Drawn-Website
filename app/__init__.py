# ============================================
# APP INITIALIZATION — Drawn Web Project
# ============================================

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from .models import db, User


# ============================================
# FACTORY FUNCTION TO CREATE APP
# ============================================
def create_app():
    """Create and configure the Flask app."""
    app = Flask(__name__, instance_relative_config=True)

    # --------------------------------------------
    # BASIC CONFIGURATION
    # --------------------------------------------
    app.config['SECRET_KEY'] = 'super-secret-key-change-later'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # --------------------------------------------
    # ENSURE INSTANCE FOLDER EXISTS
    # --------------------------------------------
    # Flask automatically knows where the instance folder is when using instance_relative_config=True
    if not os.path.exists(app.instance_path):
        os.makedirs(app.instance_path, exist_ok=True)

    # Path for SQLite database inside /instance
    db_file = os.path.join(app.instance_path, 'drawnweb.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_file}"

    # --------------------------------------------
    # UPLOAD FOLDER SETUP
    # --------------------------------------------
    upload_folder = os.path.join(app.root_path, 'static', 'uploads')
    os.makedirs(upload_folder, exist_ok=True)
    app.config['UPLOAD_FOLDER'] = upload_folder

    # --------------------------------------------
    # INITIALIZE EXTENSIONS
    # --------------------------------------------
    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = 'general_bp.login'
    login_manager.login_message_category = "info"
    login_manager.init_app(app)

    # --------------------------------------------
    # USER LOADER (Flask-Login)
    # --------------------------------------------
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # --------------------------------------------
    # BLUEPRINT REGISTRATION
    # --------------------------------------------
    from app.routes.admin_routes import admin_bp
    from app.routes.artist_routes import artist_bp
    from app.routes.client_routes import client_bp
    from app.routes.general_routes import general_bp

    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(artist_bp, url_prefix='/artist')
    app.register_blueprint(client_bp, url_prefix='/client')
    app.register_blueprint(general_bp)

    # --------------------------------------------
    # CREATE DATABASE IF NOT EXISTS
    # --------------------------------------------
    with app.app_context():
        db.create_all()

    return app
