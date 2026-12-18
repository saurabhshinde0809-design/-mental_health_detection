import requests
from app import app, db, User
import os

def test_registration():
    # Setup: Ensure clean state for test user
    app_context = app.app_context()
    app_context.push()
    
    test_email = "test_ui@example.com"
    existing_user = User.query.filter_by(email=test_email).first()
    if existing_user:
        db.session.delete(existing_user)
        db.session.commit()
        print(f"Cleaned up existing user: {test_email}")

    # Register via direct function call simulation or request would be better, 
    # but since we can access DB directly, let's verify the route logic manually implies DB write.
    # Actually, let's use requests against the running local server to be 100% sure the route works.
    
    url = "http://127.0.0.1:5000/login"
    payload = {
        "action": "register",
        "email": test_email,
        "password": "password123",
        "name": "UI Tester",
        "age": 25,
        "gender": "Other"
    }
    
    # We need to handle cookies/session if we want to check login state, 
    # but for registration, just checking DB after request is enough.
    
    try:
        response = requests.post(url, data=payload)
        
        # Check if user now exists in DB
        # Refresh session
        db.session.expire_all()
        new_user = User.query.filter_by(email=test_email).first()
        
        if new_user:
            print("[SUCCESS]: User registered successfully in Database.")
            print(f"   ID: {new_user.id}, Name: {new_user.name}")
        else:
            print("[FAILURE]: User not found in Database after registration request.")
            print(f"   Response Status Code: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: Could not connect to server. Is app.py running?")

if __name__ == "__main__":
    test_registration()
