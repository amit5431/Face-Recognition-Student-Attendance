
import sqlite3

DB_PATH = "database/attendance.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Total students
cursor.execute("SELECT COUNT(*) FROM Students")
total_students = cursor.fetchone()[0]

# Total attendance records
cursor.execute("SELECT COUNT(*) FROM Attendance")
total_attendance = cursor.fetchone()[0]

# Today's attendance
cursor.execute("""
    SELECT COUNT(DISTINCT student_id)
    FROM Attendance
    WHERE attendance_date = date('now', 'localtime')
""")
today_attendance = cursor.fetchone()[0]

print("\n===== ATTENDANCE REPORT =====")
print("Total Students:", total_students)
print("Total Attendance Records:", total_attendance)
print("Today's Present Students:", today_attendance)

# Attendance details
cursor.execute("""
    SELECT student_id, attendance_date, attendance_time
    FROM Attendance
    ORDER BY id DESC
""")

print("\n===== ATTENDANCE DETAILS =====")
for row in cursor.fetchall():
    print(row)

conn.close()
