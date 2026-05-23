"""
tab_courses.py
"Courses" tab — full CRUD with teacher assignment.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from utils.styles import FG_ERROR, FG_SUCCESS, make_button, add_scrolled_treeview
from utils.validators import validate_course_form
import database.courses_dao as dao
import database.teachers_dao as t_dao


class CoursesTab(ttk.Frame):
    """Courses management tab frame."""

    COLUMNS = {
        "course_id":    ("ID",          55),
        "course_code":  ("Code",        90),
        "course_name":  ("Name",       220),
        "credits":      ("Credits",     75),
        "teacher_name": ("Teacher",    190),
    }

    def __init__(self, parent):
        super().__init__(parent, style="TFrame")
        self._selected_id: int | None = None
        self._teacher_map: dict[str, int] = {}  # "Name" → teacher_id
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        hdr = ttk.Frame(self, style="Panel.TFrame")
        hdr.pack(fill="x", padx=16, pady=(16, 0))
        ttk.Label(hdr, text="📚  Courses",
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

        ttk.Label(form, text="Course Form",
                  style="Title.TLabel").pack(pady=(12, 10), padx=12, anchor="w")

        # Simple text fields
        simple_fields = [
            ("Course Code *", "_var_code"),
            ("Name *",        "_var_name"),
            ("Credits *",     "_var_credits"),
        ]
        for label, attr in simple_fields:
            ttk.Label(form, text=label, style="Panel.TLabel").pack(
                anchor="w", padx=12, pady=(6, 0))
            var = tk.StringVar()
            setattr(self, attr, var)
            ttk.Entry(form, textvariable=var, width=26).pack(
                padx=12, pady=(2, 0), fill="x")

        # Teacher selection
        ttk.Label(form, text="Teacher",
                  style="Panel.TLabel").pack(anchor="w", padx=12, pady=(6, 0))
        self._var_teacher = tk.StringVar()
        self._cmb_teacher = ttk.Combobox(form, textvariable=self._var_teacher,
                                          state="readonly", width=24)
        self._cmb_teacher.pack(padx=12, pady=(2, 0), fill="x")

        self._lbl_err = ttk.Label(form, text="", style="Error.TLabel",
                                  wraplength=240)
        self._lbl_err.pack(padx=12, pady=(8, 0), anchor="w")

        btn_fr = ttk.Frame(form, style="Panel.TFrame")
        btn_fr.pack(padx=12, pady=12, fill="x")
        make_button(btn_fr, "➕ Add",
                    command=self._add, style_name="Accent.TButton").pack(
            fill="x", pady=(0, 4))
        make_button(btn_fr, "✏️ Update",
                    command=self._update).pack(fill="x", pady=(0, 4))
        make_button(btn_fr, "🗑️ Delete",
                    command=self._delete, style_name="Danger.TButton").pack(
            fill="x", pady=(0, 4))
        make_button(btn_fr, "🔄 Reset",
                    command=self._clear_form).pack(fill="x")

    def _build_table(self, parent) -> None:
        tbl_fr = ttk.Frame(parent, style="TFrame")
        tbl_fr.pack(side="left", fill="both", expand=True)
        _, self._tree = add_scrolled_treeview(tbl_fr, self.COLUMNS)
        self._tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── CRUD ──────────────────────────────────────────────────────────────────
    def _add(self) -> None:
        errors = validate_course_form(
            self._var_code.get(), self._var_name.get(), self._var_credits.get()
        )
        if errors:
            self._show_error("\n".join(errors))
            return
        try:
            dao.add_course(
                self._var_code.get(), self._var_name.get(),
                int(self._var_credits.get()),
                self._teacher_map.get(self._var_teacher.get())
            )
            self._show_ok("Course added.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    def _update(self) -> None:
        if not self._selected_id:
            self._show_error("Select a course in the table.")
            return
        errors = validate_course_form(
            self._var_code.get(), self._var_name.get(), self._var_credits.get()
        )
        if errors:
            self._show_error("\n".join(errors))
            return
        try:
            dao.update_course(
                self._selected_id,
                self._var_code.get(), self._var_name.get(),
                int(self._var_credits.get()),
                self._teacher_map.get(self._var_teacher.get())
            )
            self._show_ok("Course updated.")
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    def _delete(self) -> None:
        if not self._selected_id:
            self._show_error("Select a course to delete.")
            return
        if not messagebox.askyesno("Confirmation", "Delete this course?"):
            return
        try:
            dao.delete_course(self._selected_id)
            self._show_ok("Course deleted.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    # ── Table ─────────────────────────────────────────────────────────────────
    def refresh(self) -> None:
        """Reloads courses and the teacher dropdown list."""
        self._reload_teachers()
        query = self._var_search.get().strip() if hasattr(self, "_var_search") else ""
        rows = dao.search_courses(query) if query else dao.get_all_courses()
        for item in self._tree.get_children():
            self._tree.delete(item)
        for r in rows:
            self._tree.insert("", "end", values=(
                r["course_id"], r["course_code"], r["course_name"],
                r["credits"], r.get("teacher_name") or "—"
            ))

    def _reload_teachers(self) -> None:
        """Updates the teacher dropdown list."""
        teachers = t_dao.get_all_teachers()
        self._teacher_map = {
            f"{t['first_name']} {t['last_name']}": t["teacher_id"]
            for t in teachers
        }
        options = ["— not assigned —"] + list(self._teacher_map.keys())
        self._cmb_teacher["values"] = options
        if not self._var_teacher.get():
            self._var_teacher.set(options[0])

    def _on_select(self, _event=None) -> None:
        selected = self._tree.selection()
        if not selected:
            return
        vals = self._tree.item(selected[0], "values")
        self._selected_id = int(vals[0])
        self._var_code.set(vals[1])
        self._var_name.set(vals[2])
        self._var_credits.set(vals[3])
        teacher_name = vals[4] if vals[4] != "—" else "— not assigned —"
        self._var_teacher.set(teacher_name)
        self._lbl_err.config(text="")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _clear_form(self) -> None:
        self._selected_id = None
        for attr in ("_var_code", "_var_name", "_var_credits"):
            getattr(self, attr).set("")
        self._var_teacher.set("— not assigned —")
        self._lbl_err.config(text="")

    def _show_error(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_ERROR)

    def _show_ok(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_SUCCESS)
