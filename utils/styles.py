"""
styles.py
Common styles, colors, and helper functions for the entire application.
"""

import tkinter as tk
from tkinter import ttk


# ── Color Palette ─────────────────────────────────────────────────────────────
BG_MAIN       = "#1e1e2e"   # window background
BG_PANEL      = "#2a2a3e"   # panel / frame background
BG_ENTRY      = "#313147"   # entry field background
BG_TREE       = "#252535"   # table background
FG_MAIN       = "#cdd6f4"   # main text
FG_ACCENT     = "#89b4fa"   # accent (blue)
FG_SUCCESS    = "#a6e3a1"   # green
FG_ERROR      = "#f38ba8"   # red
FG_WARN       = "#fab387"   # orange
BG_BTN        = "#45475a"   # buttons
BG_BTN_ACT    = "#89b4fa"   # active button
FG_BTN        = "#cdd6f4"
FG_BTN_ACT    = "#1e1e2e"

FONT_TITLE    = ("Segoe UI", 16, "bold")
FONT_LABEL    = ("Segoe UI", 10)
FONT_ENTRY    = ("Segoe UI", 10)
FONT_BTN      = ("Segoe UI", 10, "bold")
FONT_TREE     = ("Segoe UI", 10)
FONT_TREE_HDR = ("Segoe UI", 10, "bold")


def configure_styles() -> None:
    """Applies global ttk styles."""
    style = ttk.Style()
    style.theme_use("clam")

    # Notebook (tabs)
    style.configure("TNotebook",
                    background=BG_MAIN, borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=BG_PANEL, foreground=FG_MAIN,
                    font=FONT_BTN, padding=[14, 6])
    style.map("TNotebook.Tab",
              background=[("selected", BG_BTN_ACT)],
              foreground=[("selected", FG_BTN_ACT)])

    # Frame
    style.configure("TFrame", background=BG_MAIN)
    style.configure("Panel.TFrame", background=BG_PANEL)

    # Label
    style.configure("TLabel",
                    background=BG_MAIN, foreground=FG_MAIN,
                    font=FONT_LABEL)
    style.configure("Title.TLabel",
                    background=BG_PANEL, foreground=FG_ACCENT,
                    font=FONT_TITLE)
    style.configure("Panel.TLabel",
                    background=BG_PANEL, foreground=FG_MAIN,
                    font=FONT_LABEL)
    style.configure("Error.TLabel",
                    background=BG_PANEL, foreground=FG_ERROR,
                    font=FONT_LABEL)
    style.configure("Success.TLabel",
                    background=BG_PANEL, foreground=FG_SUCCESS,
                    font=FONT_LABEL)

    # Button
    style.configure("TButton",
                    background=BG_BTN, foreground=FG_BTN,
                    font=FONT_BTN, borderwidth=0, relief="flat",
                    padding=[10, 5])
    style.map("TButton",
              background=[("active", FG_ACCENT)],
              foreground=[("active", FG_BTN_ACT)])
    style.configure("Accent.TButton",
                    background=FG_ACCENT, foreground=FG_BTN_ACT,
                    font=FONT_BTN, borderwidth=0, padding=[10, 5])
    style.map("Accent.TButton",
              background=[("active", "#74c7ec")],
              foreground=[("active", FG_BTN_ACT)])
    style.configure("Danger.TButton",
                    background="#f38ba8", foreground=FG_BTN_ACT,
                    font=FONT_BTN, borderwidth=0, padding=[10, 5])
    style.map("Danger.TButton",
              background=[("active", "#e06c8a")])

    # Entry
    style.configure("TEntry",
                    fieldbackground=BG_ENTRY, foreground=FG_MAIN,
                    font=FONT_ENTRY, borderwidth=1,
                    insertcolor=FG_MAIN)

    # Combobox
    style.configure("TCombobox",
                    fieldbackground=BG_ENTRY, foreground=FG_MAIN,
                    background=BG_BTN, font=FONT_ENTRY)
    style.map("TCombobox",
              fieldbackground=[("readonly", BG_ENTRY)],
              foreground=[("readonly", FG_MAIN)],
              selectbackground=[("readonly", FG_ACCENT)],
              selectforeground=[("readonly", FG_BTN_ACT)])

    # Treeview
    style.configure("Treeview",
                    background=BG_TREE, foreground=FG_MAIN,
                    fieldbackground=BG_TREE, font=FONT_TREE,
                    rowheight=28, borderwidth=0)
    style.configure("Treeview.Heading",
                    background=BG_PANEL, foreground=FG_ACCENT,
                    font=FONT_TREE_HDR, relief="flat")
    style.map("Treeview",
              background=[("selected", FG_ACCENT)],
              foreground=[("selected", FG_BTN_ACT)])

    # Scrollbar
    style.configure("Vertical.TScrollbar",
                    background=BG_BTN, troughcolor=BG_MAIN,
                    borderwidth=0, arrowcolor=FG_MAIN)
    style.configure("Horizontal.TScrollbar",
                    background=BG_BTN, troughcolor=BG_MAIN,
                    borderwidth=0, arrowcolor=FG_MAIN)

    # Separator
    style.configure("TSeparator", background=BG_BTN)


def make_entry(parent, textvariable=None, width=28, **kw) -> ttk.Entry:
    """Creates a styled entry field."""
    return ttk.Entry(parent, textvariable=textvariable,
                     width=width, font=FONT_ENTRY, **kw)


def make_label(parent, text, style_name="Panel.TLabel", **kw) -> ttk.Label:
    """Creates a styled label."""
    return ttk.Label(parent, text=text, style=style_name, **kw)


def make_button(parent, text, command, style_name="TButton", **kw) -> ttk.Button:
    """Creates a styled button."""
    return ttk.Button(parent, text=text, command=command,
                      style=style_name, **kw)


def add_scrolled_treeview(parent, columns: dict, **kwargs) -> tuple:
    """
    Creates a Treeview with vertical and horizontal scrollbars.
    columns: {id: (header, width)}
    Returns (frame, tree).
    """
    frame = ttk.Frame(parent, style="TFrame")
    frame.pack(fill="both", expand=True, pady=(4, 0))

    v_scroll = ttk.Scrollbar(frame, orient="vertical",
                             style="Vertical.TScrollbar")
    v_scroll.pack(side="right", fill="y")

    h_scroll = ttk.Scrollbar(frame, orient="horizontal",
                             style="Horizontal.TScrollbar")
    h_scroll.pack(side="bottom", fill="x")

    col_ids = list(columns.keys())
    if "height" not in kwargs:
        kwargs["height"] = 5
        
    tree = ttk.Treeview(frame, columns=col_ids, show="headings",
                        yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set, style="Treeview", **kwargs)
    v_scroll.config(command=tree.yview)
    h_scroll.config(command=tree.xview)

    for col_id, (header, width) in columns.items():
        tree.heading(col_id, text=header,
                     command=lambda c=col_id: _sort_tree(tree, c, False))
        tree.column(col_id, width=width, minwidth=width, anchor="w")

    tree.pack(side="left", fill="both", expand=True)
    return frame, tree


def _sort_tree(tree: ttk.Treeview, col: str, reverse: bool) -> None:
    """Sorts Treeview rows by clicking on header (R5)."""
    data = [(tree.set(k, col), k) for k in tree.get_children("")]
    try:
        data.sort(key=lambda t: int(t[0]), reverse=reverse)
    except ValueError:
        data.sort(key=lambda t: t[0].lower(), reverse=reverse)
    for index, (_, k) in enumerate(data):
        tree.move(k, "", index)
    tree.heading(col, command=lambda: _sort_tree(tree, col, not reverse))
