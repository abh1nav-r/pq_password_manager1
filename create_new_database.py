#!/usr/bin/env python3

from app import app, db
from models import User, PasswordEntry

def create_new_database():
    print("🔄 Creating new database with updated schema...")
    
    with app.app_context():
        # Drop all tables (if they exist)
        db.drop_all()
        
        # Create all tables with the new schema
        db.create_all()
        
        # Verify the schema was created correctly
        inspector = db.inspect(db.engine)
        user_columns = [col['name'] for col in inspector.get_columns('user')]
        password_columns = [col['name'] for col in inspector.get_columns('password_entry')]
        
        print("✅ New database created successfully!")
        print("User table columns:", user_columns)
        print("Password_entry table columns:", password_columns)
        
        # Check if Kyber columns are present
        kyber_columns = ['kyber_public_key', 'kyber_secret_key']
        if all(col in user_columns for col in kyber_columns):
            print("🎉 Kyber columns are present in user table!")
        else:
            print("❌ Kyber columns are missing from user table")
            
        if 'kyber_ciphertext' in password_columns:
            print("🎉 kyber_ciphertext column is present in password_entry table!")
        else:
            print("❌ kyber_ciphertext column is missing from password_entry table")

if __name__ == "__main__":
    create_new_database()