import sqlite3

# This script sets up the database and tables for the first time.

# Connect to the database (this will create the file if it doesn't exist)
connection = sqlite3.connect('voting.db')
cursor = connection.cursor()

# --- Create 'users' table ---
# Stores voter ID, hashed password, and whether they have voted (0=False, 1=True)
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voter_id TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    has_voted INTEGER DEFAULT 0
)
''')
print("✅ Table 'users' created successfully.")

# --- Create 'candidates' table ---
# Stores the names of the candidates
cursor.execute('''
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
)
''')
print("✅ Table 'candidates' created successfully.")

# --- Add Initial Candidates ---
initial_candidates = ['Alice Smith', 'Bob Johnson', 'Charlie Brown']
try:
    # The '?' is a placeholder to prevent SQL injection
    cursor.executemany('INSERT INTO candidates (name) VALUES (?)', [(name,) for name in initial_candidates])
    print("✅ Initial candidates added.")
except sqlite3.IntegrityError:
    print("⚠️ Candidates already exist, skipping insertion.")


# Save (commit) the changes and close the connection
connection.commit()
connection.close()

print("\nDatabase setup complete. You can now run the main app.")