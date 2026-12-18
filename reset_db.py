from app import app
from models import db, User
import os

db_path = os.path.join('instance', 'site.db')

with app.app_context():
    print("Dropping all tables...")
    db.drop_all()
    print("Creating all tables from current models...")
    db.create_all()
    
    # Create a default user to make testing easy
    test_user = User.query.filter_by(email="test@example.com").first()
    if not test_user:
        print("Creating test user: test@example.com / password123")
        from werkzeug.security import generate_password_hash
        user = User(
            email="test@example.com",
            name="Test User",
            password=generate_password_hash("password123", method='scrypt')
        )
        db.session.add(user)
        db.session.commit()
    
    print("Database reset and initialized successfully.")
