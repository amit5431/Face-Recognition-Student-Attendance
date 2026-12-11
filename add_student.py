import sqlite3
import os

DB_PATH = "database/attendance.db"
IMAGE_DIR = "static/Files/Images"

student_id = input("Enter Student ID: ").strip()

image_path = os.path.join(IMAGE_DIR, student_id + ".jpg")

if not os.path.exists(image_path):
    print("Student image not found:", image_path)
    exit()

name = input("Enter Student Name: ")
major = input("Enter Department: ")
standing = input("Enter Standing: ")
year = int(input("Enter Current Year: "))
starting_year = int(input("Enter Starting Year: "))

conn = sqlite3.connect(DB_PATH)

try:
    conn.execute("""
        INSERT INTO Students
        (id, name, major, standing, year, starting_year,
         total_attendance, last_attendance_time)
        VALUES (?, ?, ?, ?, ?, ?, 0, NULL)
    """, (
        student_id, name, major, standing,
        year, starting_year
    ))

    conn.commit()
    print("Student added successfully!")

except sqlite3.IntegrityError:
    print("This Student ID already exists.")

finally:
    conn.close()