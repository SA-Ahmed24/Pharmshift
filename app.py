from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.security import generate_password_hash
from email_service import mail, send_verification_email, send_welcome_email, send_password_reset_email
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

    from models import User, Review

    @login_manager.user_loader
    def load_user(id):
        return db.session.get(User, int(id))

    @app.route('/')
    def home():
        featured_reviews = Review.query.filter_by(is_featured=True).order_by(Review.created_at.desc()).limit(3).all()
        return render_template('home.html', featured_reviews=featured_reviews)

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
            
            flash('Registration successful! You can now login.', 'success')
            return redirect(url_for('login'))

        return render_template('signup.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            user = User.query.filter_by(email=email).first()

            if user and user.check_password(password):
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

    @app.route('/request-reset-password', methods=['GET', 'POST'])
    def request_reset_password():
        if request.method == 'POST':
            email = request.form.get('email')
            user = User.query.filter_by(email=email).first()
            
            if user:
                send_password_reset_email(user)
                db.session.commit()
            
            flash('If your email exists in our system, you will receive a password reset link.', 'info')
            return redirect(url_for('login'))
        
        return render_template('request_reset.html')

    @app.route('/reset-password/<token>', methods=['GET', 'POST'])
    def reset_password(token):
        user = User.query.filter_by(reset_token=token).first()
        
        if not user or not user.check_reset_token(token):
            flash('Invalid or expired reset token', 'danger')
            return redirect(url_for('login'))
        
        if request.method == 'POST':
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            if password != confirm_password:
                flash('Passwords do not match', 'danger')
                return redirect(url_for('reset_password', token=token))
            
            if len(password) < 8:
                flash('Password must be at least 8 characters long', 'danger')
                return redirect(url_for('reset_password', token=token))
            
            user.set_password(password)
            user.reset_token = None
            user.reset_token_expiry = None
            db.session.commit()
            
            flash('Your password has been reset successfully! You can now login.', 'success')
            return redirect(url_for('login'))
        
        return render_template('reset_password.html')

    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('home'))

    @app.route('/reviews', methods=['GET'])
    def reviews():
        reviews = Review.query.order_by(Review.created_at.desc()).all()
        return render_template('reviews.html', reviews=reviews)

    @app.route('/reviews/add', methods=['GET', 'POST'])
    @login_required
    def add_review():
        if request.method == 'POST':
            content = request.form.get('content')
            rating = request.form.get('rating')
            
            if not content or not rating:
                flash('Please fill in all fields', 'danger')
                return redirect(url_for('add_review'))
            
            try:
                rating = int(rating)
                if not (1 <= rating <= 5):
                    raise ValueError
            except ValueError:
                flash('Rating must be between 1 and 5', 'danger')
                return redirect(url_for('add_review'))
            
            review = Review(content=content, rating=rating, user_id=current_user.id)
            db.session.add(review)
            db.session.commit()
            
            flash('Your review has been added successfully!', 'success')
            return redirect(url_for('reviews'))
        
        return render_template('add_review.html')

    with app.app_context():
        db.create_all()

    return app

app = create_app()
