import os
from flask import Flask
from config import Config
from utils.db import init_db
from routes.auth_routes import auth_bp
from routes.task_routes import task_bp
from routes.category_routes import category_bp
from routes.dashboard_routes import dashboard_bp

from routes.calendar_routes import calendar_bp

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Base config from config.py
    app.config.from_object(Config)

    # Optional instance config (ignored if missing)
    instance_config_path = os.path.join(app.instance_path, "config.py")
    if os.path.exists(instance_config_path):
        app.config.from_pyfile("config.py", silent=True)

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Initialise database (creates tables if not exist)
    with app.app_context():
        init_db()

    # Register blueprints
    app.register_blueprint(calendar_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(dashboard_bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
