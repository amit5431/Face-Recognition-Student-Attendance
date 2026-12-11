
import sqlite3
import os

# Database folder
os.makedirs("database", exist_ok=True)

# Connect to database
conn = sqlite3.connect("database/attendance.db")
cursor = conn.cursor()

# Students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Students (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    major TEXT,
    standing TEXT,
    year INTEGER,
    starting_year INTEGER,
    total_attendance INTEGER DEFAULT 0,
    last_attendance_time TEXT
)
""")

# Attendance history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    attendance_date TEXT NOT NULL,
    attendance_time TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES Students(id)
)
""")

conn.commit()
conn.close()

print("Database created successfully!")
print("Location: database/attendance.db")
