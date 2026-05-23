"""Removed."""

from database.db_manager import get_connection


def add_student(first_name: str, last_name: str, email: str,
                phone: str = "", dob: str = "") -> int:
    """Removed."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO students (first_name, last_name, email, phone, date_of_birth)
            VALUES (?, ?, ?, ?, ?)
        """, (first_name.strip(), last_name.strip(), email.strip(),
              phone.strip() or None, dob.strip() or None))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_students() -> list:
    """Removed."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM students ORDER BY student_id ASC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search_students(query: str) -> list:
    """Removed."""
    conn = get_connection()
    try:
        like = f"%{query}%"
        rows = conn.execute("""
            SELECT * FROM students
            WHERE CAST(student_id AS TEXT) LIKE ?
               OR first_name  LIKE ?
               OR last_name   LIKE ?
               OR email       LIKE ?
            ORDER BY student_id ASC
        """, (like, like, like, like)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_student(student_id: int, first_name: str, last_name: str,
                   email: str, phone: str = "", dob: str = "") -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE students
            SET first_name=?, last_name=?, email=?, phone=?, date_of_birth=?
            WHERE student_id=?
        """, (first_name.strip(), last_name.strip(), email.strip(),
              phone.strip() or None, dob.strip() or None, student_id))
        conn.commit()
    finally:
        conn.close()


def delete_student(student_id: int) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM students WHERE student_id=?", (student_id,))
        row = conn.execute("SELECT COUNT(*) FROM students").fetchone()
        if row and row[0] == 0:
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name='students'")
            except Exception:
                pass
        conn.commit()
    finally:
        conn.close()


def get_student_by_id(student_id: int) -> dict | None:
    """Removed."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM students WHERE student_id=?", (student_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
