"""
login_window.py
Login window (O1) — validates administrator credentials.
"""

import tkinter as tk
from tkinter import ttk

from utils.styles import (
    BG_MAIN, BG_PANEL, FG_ACCENT, FG_ERROR, FG_MAIN,
    FONT_TITLE, FONT_LABEL, FONT_BTN, configure_styles,
    FG_BTN_ACT
)
from database.db_manager import get_connection


class LoginWindow(tk.Tk):
    """Main startup window — authorization form."""

    def __init__(self):
        super().__init__()
        configure_styles()
        self.title("School Manager — Login")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self._authenticated = False
        self._build_ui()
        self._center()

    # ── Build UI ───────────────────────────────────────────────────────────────
    def _build_ui(self) -> None:
        outer = tk.Frame(self, bg=BG_MAIN, padx=30, pady=30)
        outer.pack(fill="both", expand=True)

        # Header
        tk.Label(outer, text="🎓 School Manager",
                 bg=BG_MAIN, fg=FG_ACCENT, font=FONT_TITLE).pack(pady=(0, 6))
        tk.Label(outer, text="Educational Process Management System",
                 bg=BG_MAIN, fg=FG_MAIN,
                 font=("Segoe UI", 9)).pack(pady=(0, 20))

        # Form card
        card = tk.Frame(outer, bg=BG_PANEL, padx=24, pady=20)
        card.pack(fill="x")

        tk.Label(card, text="Username", bg=BG_PANEL, fg=FG_MAIN,
                 font=FONT_LABEL).pack(anchor="w")
        self._var_user = tk.StringVar()
        ttk.Entry(card, textvariable=self._var_user,
                  width=30, font=FONT_LABEL).pack(fill="x", pady=(2, 10))

        tk.Label(card, text="Password", bg=BG_PANEL, fg=FG_MAIN,
                 font=FONT_LABEL).pack(anchor="w")
        self._var_pass = tk.StringVar()
        ttk.Entry(card, textvariable=self._var_pass, show="•",
                  width=30, font=FONT_LABEL).pack(fill="x", pady=(2, 14))

        # Error message
        self._lbl_err = tk.Label(card, text="", bg=BG_PANEL, fg=FG_ERROR,
                                 font=("Segoe UI", 9))
        self._lbl_err.pack(anchor="w", pady=(0, 6))

        # Login Button
        btn = tk.Button(card, text="Log In", bg=FG_ACCENT, fg=FG_BTN_ACT,
                        font=FONT_BTN, borderwidth=0, activebackground="#74c7ec",
                        activeforeground=FG_BTN_ACT, cursor="hand2", command=self._login)
        btn.pack(fill="x", ipady=8, pady=(5, 5))

        # Hint
        tk.Label(outer, text="Default credentials: admin / admin123",
                 bg=BG_MAIN, fg="#6c7086",
                 font=("Segoe UI", 8)).pack(pady=(10, 0))

        # Enter → login
        self.bind("<Return>", lambda _e: self._login())
        self._var_user.set("admin")

    # ── Login logic ────────────────────────────────────────────────────────────
    def _login(self) -> None:
        """Validates credentials against the database."""
        username = self._var_user.get().strip()
        password = self._var_pass.get().strip()

        if not username or not password:
            self._lbl_err.config(text="Please enter username and password.")
            return

        try:
            conn = get_connection()
            row = conn.execute(
                "SELECT 1 FROM admins WHERE username=? AND password=?",
                (username, password)
            ).fetchone()
            conn.close()

            if row:
                self._authenticated = True
                self.destroy()
            else:
                self._lbl_err.config(text="Invalid username or password.")
        except Exception as exc:
            self._lbl_err.config(text=f"DB error: {exc}")

    # ── Utilities ──────────────────────────────────────────────────────────────
    def _center(self, w: int = None, h: int = None) -> None:
        """Centers the window on the screen."""
        self.update_idletasks()
        if w is None:
            w = self.winfo_reqwidth()
        if h is None:
            h = self.winfo_reqheight()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

    @property
    def authenticated(self) -> bool:
        return self._authenticated
