"""
DriveShare – Theme & Style System
==================================
Centralized dark-mode design system for the entire Tkinter UI.
Provides colors, fonts, widget factories, and reusable components.
"""

import tkinter as tk
from tkinter import ttk, font as tkfont


# ── Color Palette ──────────────────────────────────────────────────────────────
class Colors:
    # Backgrounds
    BG_DARK    = "#0f1117"   # deepest background
    BG_CARD    = "#1a1d27"   # card / panel background
    BG_INPUT   = "#242736"   # input fields
    BG_HOVER   = "#2d3148"   # hover state
    BG_NAV     = "#13151f"   # navigation bar

    # Accents
    ACCENT     = "#4f8ef7"   # primary blue
    ACCENT_DIM = "#2d5fc7"   # darker blue
    SUCCESS    = "#3ecf8e"   # green
    WARNING    = "#f5a623"   # orange
    DANGER     = "#e5534b"   # red

    # Text
    TEXT_PRI   = "#e8eaf0"   # primary text
    TEXT_SEC   = "#8b90a7"   # secondary / muted
    TEXT_DIM   = "#555870"   # very muted

    # Borders
    BORDER     = "#2a2d3e"
    BORDER_LIT = "#3d4263"


# ── Font System ────────────────────────────────────────────────────────────────
class Fonts:
    TITLE   = ("Helvetica", 22, "bold")
    HEADING = ("Helvetica", 14, "bold")
    SUBHEAD = ("Helvetica", 11, "bold")
    BODY    = ("Helvetica", 10)
    SMALL   = ("Helvetica", 9)
    MONO    = ("Courier", 10)
    NAV     = ("Helvetica", 13, "bold")
    BADGE   = ("Helvetica", 9, "bold")


# ── Theme Applicator ───────────────────────────────────────────────────────────

def apply_theme(root: tk.Tk):
    """Apply the DriveShare dark theme to the root window and ttk style."""
    root.configure(bg=Colors.BG_DARK)

    style = ttk.Style(root)
    style.theme_use("clam")

    C = Colors

    # ── General ───────────────────────────────────────────────────────────────
    style.configure(".",
        background    = C.BG_DARK,
        foreground    = C.TEXT_PRI,
        font          = Fonts.BODY,
        bordercolor   = C.BORDER,
        focuscolor    = C.ACCENT,
        relief        = "flat",
    )

    # ── Frame / LabelFrame ────────────────────────────────────────────────────
    style.configure("TFrame",       background=C.BG_DARK)
    style.configure("Card.TFrame",  background=C.BG_CARD,  relief="flat")
    style.configure("Nav.TFrame",   background=C.BG_NAV)
    style.configure("Status.TFrame",background=C.BG_NAV)

    style.configure("TLabelframe",
        background   = C.BG_CARD,
        foreground   = C.TEXT_SEC,
        bordercolor  = C.BORDER,
        relief       = "flat",
        padding      = 12,
    )
    style.configure("TLabelframe.Label",
        background   = C.BG_CARD,
        foreground   = C.ACCENT,
        font         = Fonts.SUBHEAD,
    )

    # ── Labels ────────────────────────────────────────────────────────────────
    style.configure("TLabel",
        background = C.BG_DARK,
        foreground = C.TEXT_PRI,
        font       = Fonts.BODY,
    )
    style.configure("Title.TLabel",
        background = C.BG_DARK,
        foreground = C.TEXT_PRI,
        font       = Fonts.TITLE,
    )
    style.configure("Heading.TLabel",
        background = C.BG_DARK,
        foreground = C.TEXT_PRI,
        font       = Fonts.HEADING,
    )
    style.configure("Muted.TLabel",
        background = C.BG_DARK,
        foreground = C.TEXT_SEC,
        font       = Fonts.SMALL,
    )
    style.configure("Success.TLabel",
        background = C.BG_DARK,
        foreground = C.SUCCESS,
        font       = Fonts.BODY,
    )
    style.configure("Card.TLabel",
        background = C.BG_CARD,
        foreground = C.TEXT_PRI,
        font       = Fonts.BODY,
    )
    style.configure("CardMuted.TLabel",
        background = C.BG_CARD,
        foreground = C.TEXT_SEC,
        font       = Fonts.SMALL,
    )
    style.configure("CardHeading.TLabel",
        background = C.BG_CARD,
        foreground = C.TEXT_PRI,
        font       = Fonts.SUBHEAD,
    )
    style.configure("Nav.TLabel",
        background = C.BG_NAV,
        foreground = C.TEXT_PRI,
        font       = Fonts.NAV,
    )
    style.configure("Status.TLabel",
        background = C.BG_NAV,
        foreground = C.TEXT_SEC,
        font       = Fonts.SMALL,
    )
    style.configure("Accent.TLabel",
        background = C.BG_DARK,
        foreground = C.ACCENT,
        font       = Fonts.SUBHEAD,
    )

    # ── Buttons ───────────────────────────────────────────────────────────────
    style.configure("TButton",
        background  = C.BG_INPUT,
        foreground  = C.TEXT_PRI,
        font        = Fonts.BODY,
        padding     = (12, 6),
        relief      = "flat",
        borderwidth = 0,
    )
    style.map("TButton",
        background = [("active", C.BG_HOVER), ("pressed", C.BG_HOVER)],
        foreground = [("active", C.TEXT_PRI)],
    )

    style.configure("Accent.TButton",
        background  = C.ACCENT,
        foreground  = "#ffffff",
        font        = Fonts.SUBHEAD,
        padding     = (16, 8),
        relief      = "flat",
    )
    style.map("Accent.TButton",
        background = [("active", C.ACCENT_DIM), ("pressed", C.ACCENT_DIM)],
    )

    style.configure("Success.TButton",
        background  = C.SUCCESS,
        foreground  = "#0a1a12",
        font        = Fonts.SUBHEAD,
        padding     = (14, 7),
        relief      = "flat",
    )
    style.map("Success.TButton",
        background = [("active", "#2aad72"), ("pressed", "#2aad72")],
    )

    style.configure("Danger.TButton",
        background  = C.DANGER,
        foreground  = "#ffffff",
        font        = Fonts.BODY,
        padding     = (12, 6),
        relief      = "flat",
    )
    style.map("Danger.TButton",
        background = [("active", "#c43d36"), ("pressed", "#c43d36")],
    )

    style.configure("Ghost.TButton",
        background  = C.BG_CARD,
        foreground  = C.TEXT_SEC,
        font        = Fonts.BODY,
        padding     = (10, 5),
        relief      = "flat",
    )
    style.map("Ghost.TButton",
        background = [("active", C.BG_HOVER)],
        foreground = [("active", C.TEXT_PRI)],
    )

    style.configure("Nav.TButton",
        background  = C.BG_NAV,
        foreground  = C.TEXT_SEC,
        font        = Fonts.BODY,
        padding     = (10, 5),
        relief      = "flat",
    )
    style.map("Nav.TButton",
        background = [("active", C.BG_HOVER)],
        foreground = [("active", C.ACCENT)],
    )

    # ── Entry ─────────────────────────────────────────────────────────────────
    style.configure("TEntry",
        fieldbackground = C.BG_INPUT,
        foreground      = C.TEXT_PRI,
        insertcolor     = C.ACCENT,
        bordercolor     = C.BORDER,
        lightcolor      = C.BORDER,
        darkcolor       = C.BORDER,
        relief          = "flat",
        padding         = 6,
    )
    style.map("TEntry",
        bordercolor = [("focus", C.ACCENT)],
        lightcolor  = [("focus", C.ACCENT)],
    )

    # ── Combobox ──────────────────────────────────────────────────────────────
    style.configure("TCombobox",
        fieldbackground = C.BG_INPUT,
        background      = C.BG_INPUT,
        foreground      = C.TEXT_PRI,
        arrowcolor      = C.TEXT_SEC,
        bordercolor     = C.BORDER,
        relief          = "flat",
        padding         = 5,
    )
    style.map("TCombobox",
        fieldbackground = [("readonly", C.BG_INPUT)],
        foreground      = [("readonly", C.TEXT_PRI)],
    )

    # ── Spinbox ───────────────────────────────────────────────────────────────
    style.configure("TSpinbox",
        fieldbackground = C.BG_INPUT,
        foreground      = C.TEXT_PRI,
        arrowcolor      = C.TEXT_SEC,
        bordercolor     = C.BORDER,
        relief          = "flat",
        padding         = 5,
    )

    # ── Checkbutton ───────────────────────────────────────────────────────────
    style.configure("TCheckbutton",
        background   = C.BG_CARD,
        foreground   = C.TEXT_PRI,
        indicatorcolor = C.BG_INPUT,
        font         = Fonts.BODY,
    )
    style.map("TCheckbutton",
        background        = [("active", C.BG_CARD)],
        indicatorcolor    = [("selected", C.ACCENT)],
    )

    # ── Treeview ──────────────────────────────────────────────────────────────
    style.configure("Treeview",
        background       = C.BG_CARD,
        foreground       = C.TEXT_PRI,
        fieldbackground  = C.BG_CARD,
        rowheight        = 28,
        font             = Fonts.BODY,
        borderwidth      = 0,
        relief           = "flat",
    )
    style.configure("Treeview.Heading",
        background   = C.BG_INPUT,
        foreground   = C.TEXT_SEC,
        font         = Fonts.BADGE,
        relief       = "flat",
        padding      = (8, 6),
    )
    style.map("Treeview",
        background = [("selected", C.ACCENT_DIM)],
        foreground = [("selected", "#ffffff")],
    )
    style.map("Treeview.Heading",
        background = [("active", C.BG_HOVER)],
    )

    # ── Scrollbar ─────────────────────────────────────────────────────────────
    style.configure("TScrollbar",
        background   = C.BG_CARD,
        troughcolor  = C.BG_DARK,
        arrowcolor   = C.TEXT_DIM,
        relief       = "flat",
        borderwidth  = 0,
    )
    style.map("TScrollbar",
        background = [("active", C.BG_HOVER)],
    )

    # ── Separator ─────────────────────────────────────────────────────────────
    style.configure("TSeparator", background=C.BORDER)

    # ── Notebook (tabs) ───────────────────────────────────────────────────────
    style.configure("TNotebook",
        background  = C.BG_DARK,
        borderwidth = 0,
        tabmargins  = 0,
    )
    style.configure("TNotebook.Tab",
        background  = C.BG_CARD,
        foreground  = C.TEXT_SEC,
        font        = Fonts.BODY,
        padding     = (14, 7),
        borderwidth = 0,
    )
    style.map("TNotebook.Tab",
        background = [("selected", C.BG_DARK)],
        foreground = [("selected", C.ACCENT)],
    )

    # ── PanedWindow ───────────────────────────────────────────────────────────
    style.configure("TPanedwindow", background=C.BORDER)

    # Fix the root option database for tk widgets that don't use ttk
    root.option_add("*Background",       C.BG_DARK)
    root.option_add("*Foreground",       C.TEXT_PRI)
    root.option_add("*Font",             "Helvetica 10")
    root.option_add("*Text.Background",  C.BG_INPUT)
    root.option_add("*Text.Foreground",  C.TEXT_PRI)
    root.option_add("*Text.Relief",      "flat")
    root.option_add("*Text.BorderWidth", "0")
    root.option_add("*Listbox.Background", C.BG_INPUT)
    root.option_add("*Listbox.Foreground", C.TEXT_PRI)


# ── Reusable Widget Factories ──────────────────────────────────────────────────

def make_card(parent, **kwargs) -> ttk.Frame:
    """A rounded dark card frame."""
    f = ttk.Frame(parent, style="Card.TFrame", **kwargs)
    return f


def make_label_entry(parent, label_text: str, row: int,
                     show=None, width=28, card=False) -> tk.StringVar:
    """Create a label + styled entry pair inside a grid parent."""
    lbl_style = "Card.TLabel" if card else "TLabel"
    ttk.Label(parent, text=label_text, style=lbl_style).grid(
        row=row, column=0, sticky="w", padx=(0, 12), pady=5
    )
    var = tk.StringVar()
    entry = ttk.Entry(parent, textvariable=var, show=show, width=width)
    entry.grid(row=row, column=1, sticky="ew", pady=5)
    return var


def make_section_header(parent, text: str, pady=(16, 6)) -> ttk.Label:
    """A prominent section heading label."""
    lbl = ttk.Label(parent, text=text, style="Heading.TLabel")
    lbl.pack(anchor="w", pady=pady, padx=20)
    return lbl


def make_scrolled_treeview(parent, columns: tuple, heights: int = 12,
                            col_widths: dict = None) -> ttk.Treeview:
    """Treeview + vertical scrollbar combo."""
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True, padx=20, pady=6)

    sb = ttk.Scrollbar(frame, orient="vertical")
    sb.pack(side="right", fill="y")

    tree = ttk.Treeview(frame, columns=columns, show="headings",
                        height=heights, yscrollcommand=sb.set)
    sb.config(command=tree.yview)

    for c in columns:
        tree.heading(c, text=c)
        w = (col_widths or {}).get(c, 100)
        tree.column(c, width=w, minwidth=60)

    tree.pack(side="left", fill="both", expand=True)
    return tree


def make_action_bar(parent, buttons: list, pady=10) -> ttk.Frame:
    """
    A horizontal bar of buttons.
    buttons = [("Label", style, command), ...]
    """
    bar = ttk.Frame(parent)
    bar.pack(pady=pady)
    for label, btn_style, cmd in buttons:
        ttk.Button(bar, text=label, style=btn_style, command=cmd).pack(
            side="left", padx=5
        )
    return bar


def styled_text(parent, height=4, width=36) -> tk.Text:
    """A styled tk.Text widget matching the dark theme."""
    from theme import Colors
    t = tk.Text(parent, height=height, width=width,
                bg=Colors.BG_INPUT, fg=Colors.TEXT_PRI,
                insertbackground=Colors.ACCENT,
                relief="flat", bd=4, font=Fonts.BODY,
                wrap="word")
    return t
