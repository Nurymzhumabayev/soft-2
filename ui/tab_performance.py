"""
tab_performance.py
"Performance" tab — assign grades and attendance to students enrolled in courses.
"""

import tkinter as tk
from tkinter import ttk

from utils.styles import FG_ERROR, FG_SUCCESS, make_button, add_scrolled_treeview
import database.registrations_dao as dao

GRADES = ["—", "A", "B", "C", "D", "F"]
ATTENDANCE_STATUS = ["—", "Present", "Absent", "Late", "Excused"]

class PerformanceTab(ttk.Frame):
    """Grades and attendance management tab frame."""

    COLUMNS = {
        "registration_id": ("ID",              55),
        "student_name":    ("Student",        180),
        "course_code":     ("Course Code",    100),
        "course_name":     ("Course",         200),
        "grade":           ("Grade",           75),
        "attendance":      ("Attendance",     120),
        "registered_at":   ("Registered At",  140),
    }

    def __init__(self, parent):
        super().__init__(parent, style="TFrame")
        self._selected_id: int | None = None
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        hdr = ttk.Frame(self, style="Panel.TFrame")
        hdr.pack(fill="x", padx=16, pady=(16, 0))
        ttk.Label(hdr, text="📈  Performance (Grades & Attendance)",
                  style="Title.TLabel").pack(side="left", padx=12, pady=10)

        sf = ttk.Frame(self, style="TFrame")
        sf.pack(fill="x", padx=16, pady=8)
        ttk.Label(sf, text="Search:", style="TLabel").pack(side="left", padx=(0, 6))
        self._var_search = tk.StringVar()
        self._var_search.trace_add("write", lambda *_: self.refresh())
        ttk.Entry(sf, textvariable=self._var_search, width=30).pack(side="left")
        make_button(sf, "✕",
                    command=lambda: self._var_search.set("")).pack(
            side="left", padx=6)

        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=16, pady=4)
        self._build_form(main)
        self._build_table(main)

        self._lbl_status = ttk.Label(self, text="", style="TLabel")
        self._lbl_status.pack(anchor="w", padx=20, pady=(4, 8))

    def _build_form(self, parent) -> None:
        form = ttk.Frame(parent, style="Panel.TFrame", width=270)
        form.pack(side="left", fill="y", padx=(0, 12), pady=4)
        form.pack_propagate(False)

        ttk.Label(form, text="Update Performance",
                  style="Title.TLabel").pack(pady=(12, 10), padx=12, anchor="w")

        ttk.Label(form, text="Select a record in the table first.",
                  style="Panel.TLabel").pack(anchor="w", padx=12, pady=(0, 10))

        ttk.Label(form, text="Grade",
                  style="Panel.TLabel").pack(anchor="w", padx=12)
        self._var_grade = tk.StringVar(value="—")
        self._cmb_grade = ttk.Combobox(form, textvariable=self._var_grade,
                                        values=GRADES, state="readonly", width=10)
        self._cmb_grade.pack(padx=12, pady=(4, 10), anchor="w")

        ttk.Label(form, text="Attendance",
                  style="Panel.TLabel").pack(anchor="w", padx=12)
        self._var_attendance = tk.StringVar(value="—")
        self._cmb_attendance = ttk.Combobox(form, textvariable=self._var_attendance,
                                            values=ATTENDANCE_STATUS, state="readonly", width=24)
        self._cmb_attendance.pack(padx=12, pady=(4, 0), anchor="w")

        self._lbl_err = ttk.Label(form, text="", style="Error.TLabel",
                                  wraplength=240)
        self._lbl_err.pack(padx=12, pady=(10, 0), anchor="w")

        btn_fr = ttk.Frame(form, style="Panel.TFrame")
        btn_fr.pack(padx=12, pady=12, fill="x")
        make_button(btn_fr, "✏️ Save Performance",
                    command=self._save_performance, style_name="Accent.TButton").pack(fill="x")

    def _build_table(self, parent) -> None:
        tbl_fr = ttk.Frame(parent, style="TFrame")
        tbl_fr.pack(side="left", fill="both", expand=True)
        _, self._tree = add_scrolled_treeview(tbl_fr, self.COLUMNS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── CRUD ──────────────────────────────────────────────────────────────────
    def _save_performance(self) -> None:
        if not self._selected_id:
            self._show_error("Select a record in the table.")
            return
        grade = self._var_grade.get()
        attendance = self._var_attendance.get()
        try:
            dao.update_performance(self._selected_id,
                                   None if grade == "—" else grade,
                                   None if attendance == "—" else attendance)
            self._show_ok("Performance saved.")
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    # ── Table and data ────────────────────────────────────────────────────────
    def refresh(self) -> None:
        query = self._var_search.get().strip() if hasattr(self, "_var_search") else ""
        rows = dao.search_registrations(query) if query else dao.get_all_registrations()
        for item in self._tree.get_children():
            self._tree.delete(item)
        for r in rows:
            self._tree.insert("", "end", values=(
                r["registration_id"],
                r["student_name"],
                r["course_code"],
                r["course_name"],
                r.get("grade") or "—",
                r.get("attendance") or "",
                r.get("registered_at", "")[:16],
            ))

    def _on_select(self, _event=None) -> None:
        selected = self._tree.selection()
        if not selected:
            return
        vals = self._tree.item(selected[0], "values")
        self._selected_id = int(vals[0])
        
        grade = str(vals[4]).strip()
        if grade not in GRADES:
            grade = "—"
        self._var_grade.set(grade)
        self._cmb_grade.set(grade)
        
        attendance = str(vals[5]).strip()
        if attendance not in ATTENDANCE_STATUS:
            attendance = "—"
        self._var_attendance.set(attendance)
        self._cmb_attendance.set(attendance)
        
        self._lbl_err.config(text="")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _show_error(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_ERROR)

    def _show_ok(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_SUCCESS)
