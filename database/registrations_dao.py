"""Removed."""

from database.db_manager import get_connection


def register_student(student_id: int, course_id: int) -> int:
    """Removed."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO registrations (student_id, course_id)
            VALUES (?, ?)
        """, (student_id, course_id))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_registrations() -> list:
    """Removed."""
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT r.registration_id,
                   s.student_id,
                   s.first_name || ' ' || s.last_name AS student_name,
                   c.course_id,
                   c.course_code,
                   c.course_name,
                   r.grade,
                   r.attendance,
                   r.registered_at
            FROM registrations r
            JOIN students s ON r.student_id = s.student_id
            JOIN courses  c ON r.course_id  = c.course_id
            ORDER BY r.registration_id ASC
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search_registrations(query: str) -> list:
    """Removed."""
    conn = get_connection()
    try:
        like = f"%{query}%"
        rows = conn.execute("""
            SELECT r.registration_id,
                   s.student_id,
                   s.first_name || ' ' || s.last_name AS student_name,
                   c.course_id,
                   c.course_code,
                   c.course_name,
                   r.grade,
                   r.attendance,
                   r.registered_at
            FROM registrations r
            JOIN students s ON r.student_id = s.student_id
            JOIN courses  c ON r.course_id  = c.course_id
            WHERE s.first_name LIKE ?
               OR s.last_name  LIKE ?
               OR c.course_code LIKE ?
               OR c.course_name LIKE ?
            ORDER BY r.registration_id ASC
        """, (like, like, like, like)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_performance(registration_id: int, grade: str, attendance: str) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE registrations SET grade=?, attendance=? WHERE registration_id=?
        """, (grade or None, attendance or None, registration_id))
        conn.commit()
    finally:
        conn.close()


def delete_registration(registration_id: int) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM registrations WHERE registration_id=?",
            (registration_id,)
        )
        row = conn.execute("SELECT COUNT(*) FROM registrations").fetchone()
        if row and row[0] == 0:
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name='registrations'")
            except Exception:
                pass
        conn.commit()
    finally:
        conn.close()


def get_registrations_by_student(student_id: int) -> list:
    """Removed."""
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT r.registration_id, c.course_code, c.course_name,
                   r.grade, r.attendance, r.registered_at
            FROM registrations r
            JOIN courses c ON r.course_id = c.course_id
            WHERE r.student_id = ?
            ORDER BY r.registration_id ASC
        """, (student_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
