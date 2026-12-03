import os
from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect, CSRFError
from datetime import datetime
from config import config
from database import db

# Load variables from a .env file if present (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Initialize Flask App
app = Flask(__name__)

# Load configuration
config_name = os.environ.get('FLASK_ENV') or 'development'
app.config.from_object(config.get(config_name, config['default']))

# Initialize Extensions with app
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
csrf = CSRFProtect(app)

# Import Models (after db is initialized)
from models import User, Course, Enrollment, ChatMessage, Lesson, Achievement, Certificate, Review, LessonProgress

# Import Blueprints
from routes.auth import auth_bp
from routes.courses import courses_bp
from routes.profile import profile_bp
from routes.chat import chat_bp
from routes.dashboard import dashboard_bp
from routes.advanced import advanced_bp

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(courses_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(chat_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(advanced_bp)

# User Loader
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.route('/')
def index():
    return render_template('index.html')


@app.context_processor
def inject_now():
    return {'now': datetime.utcnow()}


# Error pages
@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def server_error(e):
    db.session.rollback()
    return render_template('errors/500.html'), 500


@app.errorhandler(CSRFError)
def csrf_error(e):
    return render_template('errors/400.html', reason=e.description), 400

# Create Database Tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=app.config.get('DEBUG', False), host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
