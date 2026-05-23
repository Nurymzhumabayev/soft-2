"""Removed."""

import sqlite3
import os


DB_PATH = os.path.join(os.path.dirname(__file__), "school.db")


def get_connection() -> sqlite3.Connection:
    """Removed."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Removed."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Students ──────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name   TEXT    NOT NULL CHECK(length(first_name) > 0),
            last_name    TEXT    NOT NULL CHECK(length(last_name)  > 0),
            email        TEXT    NOT NULL UNIQUE,
            phone        TEXT,
            date_of_birth DATE,
            created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)

    # ── Teachers ──────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS teachers (
            teacher_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name   TEXT    NOT NULL CHECK(length(first_name) > 0),
            last_name    TEXT    NOT NULL CHECK(length(last_name)  > 0),
            email        TEXT    NOT NULL UNIQUE,
            department   TEXT,
            created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)

    # ── Courses ───────────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code  TEXT    NOT NULL UNIQUE,
            course_name  TEXT    NOT NULL CHECK(length(course_name) > 0),
            credits      INTEGER NOT NULL DEFAULT 3 CHECK(credits > 0),
            teacher_id   INTEGER REFERENCES teachers(teacher_id) ON DELETE SET NULL,
            created_at   TEXT    NOT NULL DEFAULT (datetime('now'))
        )
    """)
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_courses_teacher ON courses(teacher_id)"
    )

    # ── Registrations ─────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registrations (
            registration_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id      INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
            course_id       INTEGER NOT NULL REFERENCES courses(course_id)   ON DELETE CASCADE,
            grade           TEXT    CHECK(grade IN ('A','B','C','D','F', NULL)),
            attendance      TEXT,
            registered_at   TEXT    NOT NULL DEFAULT (datetime('now')),
            UNIQUE(student_id, course_id)
        )
    """)
    try:
        cursor.execute("ALTER TABLE registrations ADD COLUMN attendance TEXT")
    except sqlite3.OperationalError:
        pass

    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_reg_student ON registrations(student_id)"
    )
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_reg_course  ON registrations(course_id)"
    )

    # ── Admin () ─────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            admin_id  INTEGER PRIMARY KEY AUTOINCREMENT,
            username  TEXT NOT NULL UNIQUE,
            password  TEXT NOT NULL
        )
    """)
    #  : admin / admin123
    cursor.execute("""
        INSERT OR IGNORE INTO admins (username, password) VALUES ('admin', 'admin123')
    """)

    conn.commit()
    conn.close()
