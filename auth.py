from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from models import User, db
from encryption import verify_totp_code, generate_totp_secret, generate_recovery_codes
import pyotp

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('auth.register'))
            
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('register.html')

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            if user.two_factor_enabled:
                session['user_id'] = user.id
                return redirect(url_for('auth.verify_2fa'))
            
            login_user(user)
            return redirect(url_for('main.index'))
        
        flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/setup_2fa', methods=['GET', 'POST'])
@login_required
def setup_2fa():
    if request.method == 'POST':
        code = request.form.get('code')
        
        if verify_totp_code(current_user.two_factor_secret, code):
            current_user.two_factor_enabled = True
            current_user.recovery_codes = generate_recovery_codes()
            db.session.commit()
            return render_template('setup_2fa.html', 
                                recovery_codes=current_user.recovery_codes,
                                setup_complete=True)
        
        flash('Invalid verification code', 'danger')
    
    if not current_user.two_factor_secret:
        current_user.two_factor_secret = generate_totp_secret()
        db.session.commit()
    
    totp_uri = pyotp.totp.TOTP(current_user.two_factor_secret).provisioning_uri(
        name=current_user.username,
        issuer_name='PQ Password Manager'
    )
    return render_template('setup_2fa.html', totp_uri=totp_uri)

@auth.route('/verify_2fa', methods=['GET', 'POST'])
def verify_2fa():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user = User.query.get(session['user_id'])
    if not user or not user.two_factor_enabled:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        code = request.form.get('code')
        if code and verify_totp_code(user.two_factor_secret, code):
            login_user(user)
            session.pop('user_id', None)
            return redirect(url_for('main.index'))
        
        flash('Invalid verification code', 'danger')
    
    return render_template('verify_2fa.html')
