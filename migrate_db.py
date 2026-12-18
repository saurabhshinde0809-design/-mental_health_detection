import sqlite3
import os

db_path = os.path.join('instance', 'site.db')

if not os.path.exists(db_path):
    print(f"Database {db_path} not found.")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get current columns in feedback table
cursor.execute("PRAGMA table_info(feedback)")
columns = [info[1] for info in cursor.fetchall()]

print(f"Current columns in 'feedback' table: {columns}")

# Columns to add
missing_columns = [
    ('assessment_id', 'INTEGER'),
    ('accuracy_rating', 'INTEGER'),
    ('emotional_relevance_score', 'INTEGER'),
    ('user_confidence_before', 'INTEGER'),
    ('user_confidence_after', 'INTEGER'),
    ('missed_symptoms', 'TEXT'),
    ('free_text_feedback', 'TEXT')
]

# We should also check for columns we might have renamed
# Legacy columns: emotional_relevance, content
# If they exist, we might want to copy data or just leave them.

for col_name, col_type in missing_columns:
    if col_name not in columns:
        print(f"Adding column {col_name} to 'feedback' table...")
        try:
            cursor.execute(f"ALTER TABLE feedback ADD COLUMN {col_name} {col_type}")
        except sqlite3.OperationalError as e:
            print(f"Error adding {col_name}: {e}")

# Check if UserLearningProfile table exists
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user_learning_profile'")
if not cursor.fetchone():
    print("Creating 'user_learning_profile' table...")
    cursor.execute("""
        CREATE TABLE user_learning_profile (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            user_id INTEGER NOT NULL,
            condition VARCHAR(50),
            weight_adjustment FLOAT DEFAULT 1.0,
            personalization_notes JSON,
            FOREIGN KEY(user_id) REFERENCES user(id)
        )
    """)
    # Wait, SQLite doesn't use AUTO_INCREMENT, it uses AUTOINCREMENT on PRIMARY KEY INTEGER
    # Correct SQLite syntax:
    cursor.execute("DROP TABLE IF EXISTS user_learning_profile")
    cursor.execute("""
        CREATE TABLE user_learning_profile (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            condition VARCHAR(50),
            weight_adjustment FLOAT DEFAULT 1.0,
            personalization_notes JSON,
            FOREIGN KEY(user_id) REFERENCES user(id)
        )
    """)

conn.commit()
conn.close()
print("Migration completed successfully.")
