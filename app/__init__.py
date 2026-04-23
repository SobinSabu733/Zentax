from flask import Flask, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate  # Import Migrate
from flask_cors import CORS
import os
import logging
from logging.handlers import RotatingFileHandler
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_class=None):
    app = Flask(__name__)
    
    # Configure logging
    if not app.debug:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler('logs/zentax.log', maxBytes=10240, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Zentax startup')
    
    # Import configuration
    if config_class:
        app.config.from_object(config_class)
    else:
        from config import Config
        app.config.from_object(Config)
    
    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    CORS(app)
    db.init_app(app)  
    jwt.init_app(app)
    migrate = Migrate(app, db)  # Initialize Migrate with Flask app and SQLAlchemy

    # Configure database with connection pooling
    engine = create_engine(
        app.config['SQLALCHEMY_DATABASE_URI'],
        poolclass=QueuePool,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
        pool_recycle=1800  # Recycle connections after 30 minutes
    )

    # Import blueprints
    from app.auth import auth_bp
    from app.routes import main_bp
    from app.chatbot import chatbot_bp

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(main_bp, url_prefix='/api')
    app.register_blueprint(chatbot_bp, url_prefix='/chatbot')

    # Redirect root to Streamlit UI
    @app.route('/')
    def home():
        return redirect("http://localhost:8501")

    # Handle database migrations (instead of creating tables manually)
    with app.app_context():
        try:
            app.logger.info("Running migrations...")  
            migrate.init_app(app, db)  # Initialize migration commands here
        except Exception as e:
            app.logger.error(f"Error during migration: {str(e)}")

    return app