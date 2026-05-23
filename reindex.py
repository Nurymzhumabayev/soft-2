import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "school.db")

def reindex_all():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")
    
    # 1. Teachers
    teachers = conn.execute("SELECT teacher_id FROM teachers ORDER BY teacher_id ASC").fetchall()
    new_id = 1
    for row in teachers:
        old_id = row[0]
        if old_id != new_id:
            conn.execute("UPDATE courses SET teacher_id = ? WHERE teacher_id = ?", (-new_id, old_id))
            conn.execute("UPDATE teachers SET teacher_id = ? WHERE teacher_id = ?", (new_id, old_id))
            conn.execute("UPDATE courses SET teacher_id = ? WHERE teacher_id = ?", (new_id, -new_id))
        new_id += 1
    conn.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'teachers'", (new_id - 1,))
    
    # 2. Students
    students = conn.execute("SELECT student_id FROM students ORDER BY student_id ASC").fetchall()
    new_id = 1
    for row in students:
        old_id = row[0]
        if old_id != new_id:
            conn.execute("UPDATE registrations SET student_id = ? WHERE student_id = ?", (-new_id, old_id))
            conn.execute("UPDATE students SET student_id = ? WHERE student_id = ?", (new_id, old_id))
            conn.execute("UPDATE registrations SET student_id = ? WHERE student_id = ?", (new_id, -new_id))
        new_id += 1
    conn.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'students'", (new_id - 1,))
    
    # 3. Courses
    courses = conn.execute("SELECT course_id FROM courses ORDER BY course_id ASC").fetchall()
    new_id = 1
    for row in courses:
        old_id = row[0]
        if old_id != new_id:
            conn.execute("UPDATE registrations SET course_id = ? WHERE course_id = ?", (-new_id, old_id))
            conn.execute("UPDATE courses SET course_id = ? WHERE course_id = ?", (new_id, old_id))
            conn.execute("UPDATE registrations SET course_id = ? WHERE course_id = ?", (new_id, -new_id))
        new_id += 1
    conn.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'courses'", (new_id - 1,))
    
    # 4. Registrations
    regs = conn.execute("SELECT registration_id FROM registrations ORDER BY registration_id ASC").fetchall()
    new_id = 1
    for row in regs:
        old_id = row[0]
        if old_id != new_id:
            conn.execute("UPDATE registrations SET registration_id = ? WHERE registration_id = ?", (new_id, old_id))
        new_id += 1
    conn.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'registrations'", (new_id - 1,))

    conn.commit()
    conn.close()
    print("Reindexed all tables successfully!")

if __name__ == '__main__':
    reindex_all()
