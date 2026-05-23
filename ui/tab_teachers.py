"""
tab_teachers.py
"Teachers" tab — full CRUD with search and sorting.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from utils.styles import (
    FG_ERROR, FG_SUCCESS,
    make_button, add_scrolled_treeview
)
from utils.validators import validate_teacher_form
import database.teachers_dao as dao


class TeachersTab(ttk.Frame):
    """Teachers management tab frame."""

    COLUMNS = {
        "teacher_id": ("ID",          55),
        "first_name": ("First Name", 130),
        "last_name":  ("Last Name",  150),
        "email":      ("Email",      210),
        "department": ("Course", 160),
    }

    def __init__(self, parent):
        super().__init__(parent, style="TFrame")
        self._selected_id: int | None = None
        self._build_ui()
        self.refresh()

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        # Header
        hdr = ttk.Frame(self, style="Panel.TFrame")
        hdr.pack(fill="x", padx=16, pady=(16, 0))
        ttk.Label(hdr, text="👨‍🏫  Teachers",
                  style="Title.TLabel").pack(side="left", padx=12, pady=10)

        # Search
        sf = ttk.Frame(self, style="TFrame")
        sf.pack(fill="x", padx=16, pady=8)
        ttk.Label(sf, text="Search:", style="TLabel").pack(side="left", padx=(0, 6))
        self._var_search = tk.StringVar()
        self._var_search.trace_add("write", lambda *_: self.refresh())
        ttk.Entry(sf, textvariable=self._var_search, width=30).pack(side="left")
        make_button(sf, "✕",
                    command=lambda: self._var_search.set("")).pack(
            side="left", padx=6)

        # Container
        main = ttk.Frame(self, style="TFrame")
        main.pack(fill="both", expand=True, padx=16, pady=4)

        self._build_form(main)
        self._build_table(main)

        self._lbl_status = ttk.Label(self, text="", style="TLabel")
        self._lbl_status.pack(anchor="w", padx=20, pady=(4, 8))

    def _build_form(self, parent) -> None:
        form = ttk.Frame(parent, style="Panel.TFrame", width=260)
        form.pack(side="left", fill="y", padx=(0, 12), pady=4)
        form.pack_propagate(False)

        ttk.Label(form, text="Teacher Form",
                  style="Title.TLabel").pack(pady=(12, 10), padx=12, anchor="w")

        fields = [
            ("First Name *", "_var_fn"),
            ("Last Name *",  "_var_ln"),
            ("Email *",      "_var_email"),
            ("Course",   "_var_dept"),
        ]
        for label, attr in fields:
            ttk.Label(form, text=label, style="Panel.TLabel").pack(
                anchor="w", padx=12, pady=(6, 0))
            var = tk.StringVar()
            setattr(self, attr, var)
            ttk.Entry(form, textvariable=var, width=26).pack(
                padx=12, pady=(2, 0), fill="x")

        self._lbl_err = ttk.Label(form, text="", style="Error.TLabel",
                                  wraplength=230)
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
        errors = validate_teacher_form(
            self._var_fn.get(), self._var_ln.get(), self._var_email.get()
        )
        if errors:
            self._show_error("\n".join(errors))
            return
        try:
            dao.add_teacher(
                self._var_fn.get(), self._var_ln.get(),
                self._var_email.get(), self._var_dept.get()
            )
            self._show_ok("Teacher added.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    def _update(self) -> None:
        if not self._selected_id:
            self._show_error("Select a teacher in the table.")
            return
        errors = validate_teacher_form(
            self._var_fn.get(), self._var_ln.get(), self._var_email.get()
        )
        if errors:
            self._show_error("\n".join(errors))
            return
        try:
            dao.update_teacher(
                self._selected_id,
                self._var_fn.get(), self._var_ln.get(),
                self._var_email.get(), self._var_dept.get()
            )
            self._show_ok("Teacher updated.")
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    def _delete(self) -> None:
        if not self._selected_id:
            self._show_error("Select a teacher to delete.")
            return
        if not messagebox.askyesno("Confirmation",
                                   "Delete this teacher?"):
            return
        try:
            dao.delete_teacher(self._selected_id)
            self._show_ok("Teacher deleted.")
            self._clear_form()
            self.refresh()
        except Exception as exc:
            self._show_error(f"Error: {exc}")

    # ── Table ─────────────────────────────────────────────────────────────────
    def refresh(self) -> None:
        query = self._var_search.get().strip() if hasattr(self, "_var_search") else ""
        rows = dao.search_teachers(query) if query else dao.get_all_teachers()
        for item in self._tree.get_children():
            self._tree.delete(item)
        for r in rows:
            self._tree.insert("", "end", values=(
                r["teacher_id"], r["first_name"], r["last_name"],
                r["email"], r.get("department") or ""
            ))

    def _on_select(self, _event=None) -> None:
        selected = self._tree.selection()
        if not selected:
            return
        vals = self._tree.item(selected[0], "values")
        self._selected_id = int(vals[0])
        self._var_fn.set(vals[1])
        self._var_ln.set(vals[2])
        self._var_email.set(vals[3])
        self._var_dept.set(vals[4])
        self._lbl_err.config(text="")

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _clear_form(self) -> None:
        self._selected_id = None
        for attr in ("_var_fn", "_var_ln", "_var_email", "_var_dept"):
            getattr(self, attr).set("")
        self._lbl_err.config(text="")

    def _show_error(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_ERROR)

    def _show_ok(self, msg: str) -> None:
        self._lbl_err.config(text=msg, foreground=FG_SUCCESS)
