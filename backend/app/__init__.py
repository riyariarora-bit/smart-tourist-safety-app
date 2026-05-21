from flask import Flask
import os
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager

# Initialize extensions
db = SQLAlchemy()
bcrypt = Bcrypt()
jwt = JWTManager()

def create_app():
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)

    # Configure the application
    instance_db_path = os.path.join(app.instance_path, 'tourist_safety.db')
    app.config.from_mapping(
        SECRET_KEY='dev', # Change this for production
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{instance_db_path}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JWT_SECRET_KEY='a1ae90916a94a54e1a1bb46c2ea19c27538a85c95c0ea022a43a6df03662ac1c' # Change this for production
    )

    # Enable Cross-Origin Resource Sharing
    CORS(app)

    # Initialize extensions with the app instance
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # Import and register the blueprint from routes.py
    # We import here to avoid circular dependencies
    from . import routes
    app.register_blueprint(routes.main)

    return app