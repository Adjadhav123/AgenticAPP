import os
import sqlite3

# Get the directory where this script is located
current_dir = os.path.dirname(os.path.abspath(__file__))

# Create instance directory if it doesn't exist
instance_dir = os.path.join(current_dir, "instance")
os.makedirs(instance_dir, exist_ok=True)

# Create the database and table
db_path = os.path.join(instance_dir, "sudhamrit.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Create the user table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(80) UNIQUE NOT NULL,
        email VARCHAR(120) UNIQUE NOT NULL,
        password VARCHAR(80) NOT NULL
    )
''')

conn.commit()
conn.close()

print(f"Database initialized successfully at: {db_path}")