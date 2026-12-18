from app import app, db
from models import AssessmentResult, LoginHistory, User

def verify_db():
    print("Verifying database...")
    with app.app_context():
        # Create tables
        db.create_all()
        print("Tables created.")
        
        # Check if tables exist in metadata
        tables = db.metadata.tables.keys()
        print(f"Tables found: {list(tables)}")
        
        expected = ['user', 'feedback', 'assessment_result', 'login_history']
        missing = [t for t in expected if t not in tables]
        
        if not missing:
            print("SUCCESS: All new models are present in the database schema.")
        else:
            print(f"FAILURE: Missing tables: {missing}")

if __name__ == "__main__":
    verify_db()
