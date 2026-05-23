"""Removed."""

from database.db_manager import get_connection


def add_course(course_code: str, course_name: str,
               credits: int = 3, teacher_id: int | None = None) -> int:
    """Removed."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO courses (course_code, course_name, credits, teacher_id)
            VALUES (?, ?, ?, ?)
        """, (course_code.strip().upper(), course_name.strip(),
              credits, teacher_id or None))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_courses() -> list:
    """Removed."""
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT c.*,
                   t.first_name || ' ' || t.last_name AS teacher_name
            FROM courses c
            LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
            ORDER BY c.course_id ASC
        """).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search_courses(query: str) -> list:
    """Removed."""
    conn = get_connection()
    try:
        like = f"%{query}%"
        rows = conn.execute("""
            SELECT c.*,
                   t.first_name || ' ' || t.last_name AS teacher_name
            FROM courses c
            LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
            WHERE CAST(c.course_id AS TEXT) LIKE ?
               OR c.course_code  LIKE ?
               OR c.course_name  LIKE ?
            ORDER BY c.course_id ASC
        """, (like, like, like)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_course(course_id: int, course_code: str, course_name: str,
                  credits: int, teacher_id: int | None = None) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE courses
            SET course_code=?, course_name=?, credits=?, teacher_id=?
            WHERE course_id=?
        """, (course_code.strip().upper(), course_name.strip(),
              credits, teacher_id or None, course_id))
        conn.commit()
    finally:
        conn.close()


def delete_course(course_id: int) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM courses WHERE course_id=?", (course_id,))
        row = conn.execute("SELECT COUNT(*) FROM courses").fetchone()
        if row and row[0] == 0:
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name='courses'")
            except Exception:
                pass
        conn.commit()
    finally:
        conn.close()


def get_course_by_id(course_id: int) -> dict | None:
    """Removed."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM courses WHERE course_id=?", (course_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
