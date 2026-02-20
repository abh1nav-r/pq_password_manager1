from flask import Blueprint, render_template, request, redirect, url_for, flash, Response, jsonify, abort
from flask_login import login_required, current_user
from models import db, PasswordEntry, User
from encryption import generate_encryption_key, aes_encrypt, aes_decrypt
from password_utils import generate_password, analyze_password_strength
from Crypto.Random import get_random_bytes
import base64
import json
import csv
from io import StringIO

# Try to import Kyber, fallback to dummy values if not available
try:
    from kyber import Kyber512
    KYBER_AVAILABLE = True
except ImportError:
    KYBER_AVAILABLE = False
    print("Kyber not available, using fallback values")

main = Blueprint('main', __name__)

def generate_kyber_fallback():
    """Generate fallback values if Kyber is not available"""
    return base64.b64encode(b'kyber_not_available').decode(), base64.b64encode(b'fallback_ciphertext').decode()

@main.route('/')
@login_required
def index():
    entries = PasswordEntry.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', entries=entries)

@main.route('/add', methods=['GET', 'POST'])
@login_required
def add_password():
    if request.method == 'GET':
        return render_template('add_password.html')
    
    website = request.form['website']
    username = request.form['username']
    password = request.form['password']
    notes = request.form.get('notes', '')
    
    # Generate salt and encryption key
    salt = base64.b64encode(get_random_bytes(32)).decode('utf-8')
    encryption_key = generate_encryption_key(current_user.password_hash, base64.b64decode(salt))
    
    # Encrypt password
    encrypted_password = aes_encrypt(password, encryption_key)
    
    # Generate Kyber values (or fallback)
    if KYBER_AVAILABLE:
        # Generate Kyber keypair for user if not exists
        if not current_user.kyber_public_key:
            pk, sk = Kyber512.keygen()
            current_user.kyber_public_key = base64.b64encode(pk).decode('utf-8')
            current_user.kyber_secret_key = base64.b64encode(sk).decode('utf-8')
            db.session.commit()
        
        # Encrypt with Kyber
        public_key = base64.b64decode(current_user.kyber_public_key)
        ciphertext, shared_secret = Kyber512.enc(public_key)
        kyber_ciphertext = base64.b64encode(ciphertext).decode('utf-8')
    else:
        # Use fallback values
        kyber_public_key, kyber_secret_key = generate_kyber_fallback()
        if not current_user.kyber_public_key:
            current_user.kyber_public_key = kyber_public_key
            current_user.kyber_secret_key = kyber_secret_key
            db.session.commit()
        kyber_ciphertext = kyber_secret_key  # Use as fallback ciphertext
    
    # Analyze password strength
    strength = analyze_password_strength(password)
    
    # Create and save entry
    entry = PasswordEntry(
        user_id=current_user.id,
        website=website,
        username=username,
        encrypted_password=encrypted_password,
        kyber_ciphertext=kyber_ciphertext,  # Add this line
        encryption_salt=salt,
        notes=notes,
        strength_score=strength['score']
    )
    
    db.session.add(entry)
    db.session.commit()
    
    flash('Password added successfully!', 'success')
    return redirect(url_for('main.index'))

@main.route('/view/<int:entry_id>')
@login_required
def view_password(entry_id):
    entry = PasswordEntry.query.get_or_404(entry_id)
    
    if entry.user_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('main.index'))
    
    try:
        # Decrypt password
        encryption_key = generate_encryption_key(
            current_user.password_hash, 
            base64.b64decode(entry.encryption_salt)
        )
        decrypted_password = aes_decrypt(entry.encrypted_password, encryption_key)
    except Exception as e:
        flash('Decryption failed. Please try again.', 'danger')
        return redirect(url_for('main.index'))
    
    return render_template('view_password.html', entry=entry, password=decrypted_password)

@main.route('/delete/<int:entry_id>', methods=['POST'])
@login_required
def delete_password(entry_id):
    entry = PasswordEntry.query.get_or_404(entry_id)
    
    if entry.user_id != current_user.id:
        abort(403)  # Forbidden
    
    db.session.delete(entry)
    db.session.commit()
    
    flash('Password deleted successfully!', 'success')
    return redirect(url_for('main.index'))

@main.route('/generate')
@login_required
def generate_password_route():
    length = int(request.args.get('length', 16))
    include_symbols = request.args.get('symbols', 'true') == 'true'
    password = generate_password(length, include_symbols)
    return jsonify({'password': password})