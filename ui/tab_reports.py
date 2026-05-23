"""
tab_reports.py
"Reports" tab (O3) — summary statistics and JOIN queries.
"""

import tkinter as tk
from tkinter import ttk

from utils.styles import (
    BG_PANEL, FG_ACCENT, FG_MAIN, FONT_LABEL, FONT_TITLE,
    add_scrolled_treeview, make_button
)
from database.db_manager import get_connection


class ReportsTab(ttk.Frame):
    """Reports and statistics tab frame."""

    def __init__(self, parent):
        super().__init__(parent, style="TFrame")
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        hdr = ttk.Frame(self, style="Panel.TFrame")
        hdr.pack(fill="x", padx=16, pady=(16, 0))
        ttk.Label(hdr, text="📊  Reports & Statistics",
                  style="Title.TLabel").pack(side="left", padx=12, pady=10)
        make_button(hdr, "🔄 Refresh", command=self.refresh).pack(
            side="right", padx=12)

        # Counter cards
        cards_fr = ttk.Frame(self, style="TFrame")
        cards_fr.pack(fill="x", padx=16, pady=12)
        self._lbl_students  = self._make_card(cards_fr, "Students", "0")
        self._lbl_teachers  = self._make_card(cards_fr, "Teachers", "0")
        self._lbl_courses   = self._make_card(cards_fr, "Courses", "0")
        self._lbl_regs      = self._make_card(cards_fr, "Registrations", "0")

        paned = ttk.PanedWindow(self, orient="vertical")
        paned.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        # "Most Popular Courses" table
        sec1 = ttk.Frame(paned, style="TFrame")
        ttk.Label(sec1, text="🔥 Most Popular Courses",
                  style="Title.TLabel").pack(anchor="w", pady=(0, 4))
        _, self._tree_pop = add_scrolled_treeview(sec1, {
            "course_code": ("Code",       90),
            "course_name": ("Name",      240),
            "enrollments": ("Students",  100),
        })
        paned.add(sec1, weight=1)

        # "Average Grades by Course" table
        sec2 = ttk.Frame(paned, style="TFrame")
        ttk.Label(sec2, text="🎓 Average Grades by Course",
                  style="Title.TLabel").pack(anchor="w", pady=(0, 4))
        _, self._tree_grades = add_scrolled_treeview(sec2, {
            "course_code": ("Code",      90),
            "course_name": ("Name",     220),
            "avg_grade":   ("Avg GPA",  100),
            "total":       ("Total",     80),
        })
        paned.add(sec2, weight=1)

    def _make_card(self, parent, label: str, value: str) -> tk.Label:
        """Creates a counter card."""
        card = tk.Frame(parent, bg=BG_PANEL, padx=20, pady=14)
        card.pack(side="left", padx=(0, 10), fill="y")
        tk.Label(card, text=label, bg=BG_PANEL, fg=FG_MAIN,
                 font=FONT_LABEL).pack()
        lbl = tk.Label(card, text=value, bg=BG_PANEL, fg=FG_ACCENT,
                       font=("Segoe UI", 26, "bold"))
        lbl.pack()
        return lbl

    # ── Data ──────────────────────────────────────────────────────────────────
    def refresh(self) -> None:
        """Loads all data for reports."""
        try:
            conn = get_connection()

            # Counters
            self._lbl_students.config(
                text=conn.execute("SELECT COUNT(*) FROM students").fetchone()[0])
            self._lbl_teachers.config(
                text=conn.execute("SELECT COUNT(*) FROM teachers").fetchone()[0])
            self._lbl_courses.config(
                text=conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0])
            self._lbl_regs.config(
                text=conn.execute("SELECT COUNT(*) FROM registrations").fetchone()[0])

            # Popular courses
            pop_rows = conn.execute("""
                SELECT c.course_code, c.course_name,
                       COUNT(r.registration_id) AS enrollments
                FROM courses c
                LEFT JOIN registrations r ON c.course_id = r.course_id
                GROUP BY c.course_id
                ORDER BY enrollments DESC
                LIMIT 15
            """).fetchall()

            for item in self._tree_pop.get_children():
                self._tree_pop.delete(item)
            for r in pop_rows:
                self._tree_pop.insert("", "end", values=(
                    r[0], r[1], r[2]
                ))

            # Average grades (A=4, B=3, C=2, D=1, F=0)
            grade_rows = conn.execute("""
                SELECT c.course_code, c.course_name,
                       ROUND(AVG(CASE r.grade
                           WHEN 'A' THEN 4
                           WHEN 'B' THEN 3
                           WHEN 'C' THEN 2
                           WHEN 'D' THEN 1
                           WHEN 'F' THEN 0
                           ELSE NULL END), 2) AS avg_grade,
                       COUNT(r.registration_id) AS total
                FROM courses c
                LEFT JOIN registrations r ON c.course_id = r.course_id
                GROUP BY c.course_id
                HAVING total > 0
                ORDER BY avg_grade DESC NULLS LAST
            """).fetchall()

            for item in self._tree_grades.get_children():
                self._tree_grades.delete(item)
            for r in grade_rows:
                avg = f"{r[2]:.2f}" if r[2] is not None else "—"
                self._tree_grades.insert("", "end", values=(
                    r[0], r[1], avg, r[3]
                ))

            conn.close()
        except Exception as exc:
            print(f"[Reports] Load error: {exc}")
