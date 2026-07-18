import sys
import os
from sqlalchemy.orm import Session
from database.connection import SessionLocal
from models.user import User
from auth.security import verify_password, create_access_token

def test_login(email, password):
    print(f"Testing login for {email}...")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            print(f"User {email} not found")
            return
        
        print(f"User found: {user.id}")
        
        print("Verifying password...")
        is_valid = verify_password(password, user.password_hash)
        print(f"Password valid: {is_valid}")
        
        if is_valid:
            print("Creating token...")
            token = create_access_token({"sub": str(user.id)})
            print(f"Token created: {token[:20]}...")
            
            print("Calling to_dict()...")
            data = user.to_dict()
            print("to_dict() success:")
            print(data)
    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    # Test for the user reported
    test_login("vcodez.matheshwaran@gmail.com", "any_password")
