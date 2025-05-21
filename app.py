from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, current_user  # FIXED: Added 'current_user' import
from config import Config
from models import db
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.doctor import doctor_bp
from routes.patient import patient_bp
from routes.api import api_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from models import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(doctor_bp, url_prefix='/doctor')
    app.register_blueprint(patient_bp, url_prefix='/patient')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Root route: Landing page with role buttons
    @app.route('/')
    def index():
        if current_user.is_authenticated:  # If already logged in, redirect to dashboard
            return redirect(url_for(current_user.role + '.dashboard'))
        return render_template('index.html')  # New landing template

    return app

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)