"""
tab_registrations.py
"Registrations" tab — enroll students in courses, assign grades.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from utils.styles import FG_ERROR, FG_SUCCESS, make_button, add_scrolled_treeview
import database.registrations_dao as dao
import database.students_dao as s_dao
import database.courses_dao as c_dao


GRADES = ["—", "A", "B", "C", "D", "F"]


class RegistrationsTab(ttk.Frame):
    """Registrations management tab frame."""

    COLUMNS = {
        "registration_id": ("ID",              55),
        "student_name":    ("Student",        180),
        "course_code":     ("Course Code",    100),
        "course_name":     ("Course",         200),
        "registered_at":   ("Registered At",  140),
    }

    def __init__(self, parent):
        super().__init__(parent, style="TFrame")
        self._selected_id: int | None = None
        self._student_map: dict[str, int] = {}
        self._course_map:  dict[str, int] = {}
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        hdr = ttk.Frame(self, style="Panel.TFrame")
        hdr.pack(fill="x", padx=16, pady=(16, 0))
        ttk.Label(hdr, text="📋  Registrations",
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

        ttk.Label(form, text="New Registration",
                  style="Title.TLabel").pack(pady=(12, 10), padx=12, anchor="w")

        ttk.Label(form, text="Student *",
                  style="Panel.TLabel").pack(anchor="w", padx=12, pady=(6, 0))
        self._var_student = tk.StringVar()
        self._cmb_student = ttk.Combobox(form, textvariable=self._var_student,
                                          state="readonly", width=26)
        self._cmb_student.pack(padx=12, pady=(2, 0), fill="x")

        ttk.Label(form, text="Course *",
                  style="Panel.TLabel").pack(anchor="w", padx=12, pady=(8, 0))
        self._var_course = tk.StringVar()
        self._cmb_course = ttk.Combobox(form, textvariable=self._var_course,
                                         state="readonly", width=26)
        self._cmb_course.pack(padx=12, pady=(2, 0), fill="x")

        self._lbl_err = ttk.Label(form, text="", style="Error.TLabel",
                                  wraplength=240)
        self._lbl_err.pack(padx=12, pady=(10, 0), anchor="w")

        btn_fr = ttk.Frame(form, style="Panel.TFrame")
        btn_fr.pack(padx=12, pady=12, fill="x")
        make_button(btn_fr, "➕ Enroll",
                    command=self._register, style_name="Accent.TButton").pack(
            fill="x", pady=(0, 4))
        make_button(btn_fr, "🗑️ Cancel Registration",
                    command=self._delete, style_name="Danger.TButton").pack(
            fill="x")

    def _build_table(self, parent) -> None:
        tbl_fr = ttk.Frame(parent, style="TFrame")
        tbl_fr.pack(side="left", fill="both", expand=True)
        _, self._tree = add_scrolled_treeview(tbl_fr, self.COLUMNS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── CRUD ──────────────────────────────────────────────────────────────────
    def _register(self) -> None:
        student_name = self._var_student.get()
        course_name  = self._var_course.get()

        if not student_name or not course_name:
            self._show_error("Please select a student and a course.")
            return

        student_id = self._student_map.get(student_name)
        course_id  = self._course_map.get(course_name)
        if not student_id or not course_id:
            self._show_error("Could not identify the student or course.")
            return

        try:
            dao.register_student(student_id, course_id)
            self._show_ok("Student enrolled in the course.")
            self.refresh()
        except Exception as exc:
            err_str = str(exc)
            if "UNIQUE" in err_str:
                self._show_error("Student is already enrolled in this course.")
            else:
                self._show_error(f"Error: {exc}")


    def _delete(self) -> None:
        if not self._selected_id:
            self._show_error("Select a record to cancel.")
            return
        if not messagebox.askyesno("Confirmation",
                                   "Cancel the student's course registration?"):
            return
        try:
            dao.delete_registration(self._selected_id)
            self._show_ok("Registration cancelled.")
            self._selected_id = None
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    # ── Table and data ────────────────────────────────────────────────────────
    def refresh(self) -> None:
        self._reload_dropdowns()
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
                r.get("registered_at", "")[:16],
            ))

    def _reload_dropdowns(self) -> None:
        """Updates the student and course dropdown lists."""
        students = s_dao.get_all_students()
        self._student_map = {
            f"{s['first_name']} {s['last_name']} (ID:{s['student_id']})": s["student_id"]
            for s in students
        }
        self._cmb_student["values"] = list(self._student_map.keys())

        courses = c_dao.get_all_courses()
        self._course_map = {
            f"[{c['course_code']}] {c['course_name']}": c["course_id"]
            for c in courses
        }
        self._cmb_course["values"] = list(self._course_map.keys())

    def _on_select(self, _event=None) -> None:
        selected = self._tree.selection()
        if not selected:
            return
        vals = self._tree.item(selected[0], "values")
        self._selected_id = int(vals[0])
        
        student_name_in_table = str(vals[1]).strip()
        for s_val in self._student_map.keys():
            if s_val.startswith(student_name_in_table):
                self._var_student.set(s_val)
                break
                
        expected_course_str = f"[{str(vals[2]).strip()}] {str(vals[3]).strip()}"
        if expected_course_str in self._course_map:
            self._var_course.set(expected_course_str)

        self._lbl_err.config(text="")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _show_error(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_ERROR)

    def _show_ok(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_SUCCESS)
