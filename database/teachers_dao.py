"""Removed."""

from database.db_manager import get_connection


def add_teacher(first_name: str, last_name: str, email: str,
                department: str = "") -> int:
    """Removed."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO teachers (first_name, last_name, email, department)
            VALUES (?, ?, ?, ?)
        """, (first_name.strip(), last_name.strip(), email.strip(),
              department.strip() or None))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_all_teachers() -> list:
    """Removed."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM teachers ORDER BY teacher_id ASC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def search_teachers(query: str) -> list:
    """Removed."""
    conn = get_connection()
    try:
        like = f"%{query}%"
        rows = conn.execute("""
            SELECT * FROM teachers
            WHERE CAST(teacher_id AS TEXT) LIKE ?
               OR first_name  LIKE ?
               OR last_name   LIKE ?
               OR email       LIKE ?
            ORDER BY teacher_id ASC
        """, (like, like, like, like)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def update_teacher(teacher_id: int, first_name: str, last_name: str,
                   email: str, department: str = "") -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("""
            UPDATE teachers
            SET first_name=?, last_name=?, email=?, department=?
            WHERE teacher_id=?
        """, (first_name.strip(), last_name.strip(), email.strip(),
              department.strip() or None, teacher_id))
        conn.commit()
    finally:
        conn.close()


def delete_teacher(teacher_id: int) -> None:
    """Removed."""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM teachers WHERE teacher_id=?", (teacher_id,))
        row = conn.execute("SELECT COUNT(*) FROM teachers").fetchone()
        if row and row[0] == 0:
            try:
                conn.execute("DELETE FROM sqlite_sequence WHERE name='teachers'")
            except Exception:
                pass
        conn.commit()
    finally:
        conn.close()


def get_teacher_by_id(teacher_id: int) -> dict | None:
    """Removed."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM teachers WHERE teacher_id=?", (teacher_id,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()
