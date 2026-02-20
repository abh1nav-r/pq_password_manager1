#!/usr/bin/env python3

from app import app, db
from models import User

def test_database():
    print("🧪 Testing database connection and schema...")
    
    with app.app_context():
        try:
            # Try to create a test user
            test_user = User(
                username='testuser',
                password_hash='test_hash',
                kyber_public_key='test_public_key',
                kyber_secret_key='test_secret_key'
            )
            db.session.add(test_user)
            db.session.commit()
            print("✅ User creation successful!")
            
            # Query the user
            user = User.query.filter_by(username='testuser').first()
            if user:
                print("✅ User query successful!")
                print(f"Username: {user.username}")
                print(f"Has Kyber public key: {bool(user.kyber_public_key)}")
                print(f"Has Kyber secret key: {bool(user.kyber_secret_key)}")
            
            # Clean up
            db.session.delete(user)
            db.session.commit()
            print("✅ Database cleanup successful!")
            
        except Exception as e:
            print(f"❌ Database error: {e}")
            return False
    
    print("🎉 Database test completed successfully!")
    return True

if __name__ == "__main__":
    success = test_database()
    exit(0 if success else 1)