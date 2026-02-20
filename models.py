from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import json

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32))
    recovery_codes = db.Column(db.Text)
    kyber_public_key = db.Column(db.Text)  # Kyber public key
    kyber_secret_key = db.Column(db.Text)  # Kyber secret key

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class PasswordEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    website = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(120))
    encrypted_password = db.Column(db.Text, nullable=False)
    kyber_ciphertext = db.Column(db.Text, nullable=False)  # Kyber ciphertext
    encryption_salt = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text)
    strength_score = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), 
                         onupdate=db.func.now())

    user = db.relationship('User', backref=db.backref('passwords', lazy=True))