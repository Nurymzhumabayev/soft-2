"""
main_window.py
Main application window — contains a Notebook with tabs.
"""

import tkinter as tk
from tkinter import ttk

from utils.styles import BG_MAIN, FG_ACCENT, FG_MAIN, FONT_LABEL, configure_styles
from ui.tab_students     import StudentsTab
from ui.tab_teachers     import TeachersTab
from ui.tab_courses      import CoursesTab
from ui.tab_registrations import RegistrationsTab
from ui.tab_performance   import PerformanceTab
from ui.tab_reports      import ReportsTab


class MainWindow(tk.Tk):
    """Main window with navigation tabs."""

    def __init__(self):
        super().__init__()
        configure_styles()
        self.title("🎓 School Manager")
        self.configure(bg=BG_MAIN)
        self.minsize(800, 600)
        self._center(1000, 650)
        self._build_ui()

    # ── Build UI ───────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        # Top bar
        topbar = tk.Frame(self, bg="#181825", height=46)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        tk.Label(topbar, text="🎓  School Manager",
                 bg="#181825", fg=FG_ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(side="left", padx=16)
        tk.Label(topbar, text="Educational Process Management System",
                 bg="#181825", fg=FG_MAIN,
                 font=("Segoe UI", 9)).pack(side="left", padx=4)

        # Notebook
        self._nb = ttk.Notebook(self, style="TNotebook")
        self._nb.pack(fill="both", expand=True, padx=0, pady=0)

        # Tabs
        self._tab_students      = StudentsTab(self._nb)
        self._tab_teachers      = TeachersTab(self._nb)
        self._tab_courses       = CoursesTab(self._nb)
        self._tab_registrations = RegistrationsTab(self._nb)
        self._tab_performance   = PerformanceTab(self._nb)
        self._tab_reports       = ReportsTab(self._nb)

        self._nb.add(self._tab_students,      text="  👩‍🎓 Students  ")
        self._nb.add(self._tab_teachers,      text="  👨‍🏫 Teachers  ")
        self._nb.add(self._tab_courses,       text="  📚 Courses  ")
        self._nb.add(self._tab_registrations, text="  📋 Registrations  ")
        self._nb.add(self._tab_performance,   text="  📈 Performance  ")
        self._nb.add(self._tab_reports,       text="  📊 Reports  ")

        # Refresh data when switching tabs
        self._nb.bind("<<NotebookTabChanged>>", self._on_tab_change)

        # Status bar
        statusbar = tk.Frame(self, bg="#181825", height=26)
        statusbar.pack(fill="x", side="bottom")
        statusbar.pack_propagate(False)
        tk.Label(statusbar, text="Ready",
                 bg="#181825", fg="#6c7086",
                 font=("Segoe UI", 8)).pack(side="left", padx=10)

    def _on_tab_change(self, _event=None) -> None:
        """Refreshes the active tab when switching."""
        tab_index = self._nb.index(self._nb.select())
        tabs = [
            self._tab_students,
            self._tab_teachers,
            self._tab_courses,
            self._tab_registrations,
            self._tab_performance,
            self._tab_reports,
        ]
        try:
            tabs[tab_index].refresh()
        except Exception:
            pass

    # ── Utilities ──────────────────────────────────────────────────────────────
    def _center(self, w: int, h: int) -> None:
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
