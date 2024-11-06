from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.security import generate_password_hash
from email_service import mail, send_verification_email, send_welcome_email
from config import Config

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)

    login_manager.login_view = 'login'

    from models import User

    @login_manager.user_loader
    def load_user(id):
        return db.session.get(User, int(id))

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        if request.method == 'POST':
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')

            if User.query.filter_by(email=email).first():
                flash('Email already registered', 'danger')
                return redirect(url_for('signup'))

            user = User(username=username, email=email)
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            send_verification_email(user)
            flash('Please check your email to verify your account', 'info')
            return redirect(url_for('login'))

        return render_template('signup.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            user = User.query.filter_by(email=email).first()

            if user and user.check_password(password):
                if not user.email_verified:
                    flash('Please verify your email first', 'warning')
                    return redirect(url_for('login'))
                
                login_user(user)
                return redirect(url_for('dashboard'))
            
            flash('Invalid email or password', 'danger')
        
        return render_template('login.html')

    @app.route('/verify/<token>')
    def verify_email(token):
        user = User.query.filter_by(verification_token=token).first()
        
        if user:
            user.email_verified = True
            user.verification_token = None
            db.session.commit()
            
            send_welcome_email(user)
            flash('Your email has been verified! You can now login.', 'success')
        else:
            flash('Invalid verification token', 'danger')
        
        return redirect(url_for('login'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('home'))

    with app.app_context():
        db.create_all()

    return app

app = create_app()
