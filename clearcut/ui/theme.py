from __future__ import annotations

DARK = {
    "bg":        "#0b0f14",
    "surface":   "#11161d",
    "surface2":  "#18202a",
    "border":    "#232c38",
    "text":      "#e6edf3",
    "muted":     "#8b98a5",
    "accent":    "#2f81f7",
    "accent2":   "#58a6ff",
    "success":   "#2ea043",
    "warning":   "#d29922",
    "danger":    "#da3633",
}

LIGHT = {
    "bg":        "#f6f8fa",
    "surface":   "#ffffff",
    "surface2":  "#eef1f5",
    "border":    "#d0d7de",
    "text":      "#1f2328",
    "muted":     "#57606a",
    "accent":    "#0969da",
    "accent2":   "#218bff",
    "success":   "#1a7f37",
    "warning":   "#9a6700",
    "danger":    "#cf222e",
}


def build_qss(theme: dict[str, str]) -> str:
    return f"""
    QWidget {{
        background: {theme['bg']};
        color: {theme['text']};
        font-size: 13px;
        font-family: "Inter", "Segoe UI", "Ubuntu", sans-serif;
    }}
    QMainWindow, QDialog {{ background: {theme['bg']}; }}

    /* Sidebar */
    #Sidebar {{
        background: {theme['surface']};
        border-right: 1px solid {theme['border']};
    }}
    #Sidebar QPushButton {{
        background: transparent;
        color: {theme['muted']};
        text-align: left;
        padding: 10px 16px;
        border: none;
        border-radius: 6px;
        margin: 2px 8px;
        font-weight: 500;
    }}
    #Sidebar QPushButton:hover {{
        background: {theme['surface2']};
        color: {theme['text']};
    }}
    #Sidebar QPushButton:checked {{
        background: {theme['accent']};
        color: white;
    }}
    #BrandLabel {{
        color: {theme['text']};
        font-size: 16px;
        font-weight: 700;
        padding: 16px;
    }}
    #BrandSub {{
        color: {theme['muted']};
        font-size: 11px;
        padding: 0 16px 12px 16px;
    }}

    /* Cards */
    #Card {{
        background: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
    }}
    #CardTitle {{
        font-weight: 600;
        color: {theme['text']};
        padding: 4px;
    }}
    #Muted {{ color: {theme['muted']}; }}

    /* Inputs */
    QPlainTextEdit, QLineEdit, QListWidget, QTableWidget, QComboBox {{
        background: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        padding: 6px;
        selection-background-color: {theme['accent']};
    }}
    QHeaderView::section {{
        background: {theme['surface2']};
        color: {theme['muted']};
        border: none;
        padding: 6px;
        font-weight: 600;
    }}

    /* Buttons */
    QPushButton {{
        background: {theme['surface2']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        padding: 8px 14px;
        font-weight: 500;
    }}
    QPushButton:hover {{ border-color: {theme['accent2']}; }}
    QPushButton#Primary {{
        background: {theme['accent']};
        border-color: {theme['accent']};
        color: white;
    }}
    QPushButton#Primary:hover {{ background: {theme['accent2']}; }}
    QPushButton#Danger {{ color: {theme['danger']}; }}
    QPushButton:disabled {{ color: {theme['muted']}; }}

    /* Progress */
    QProgressBar {{
        background: {theme['surface2']};
        border: none;
        border-radius: 4px;
        height: 8px;
        text-align: center;
        color: transparent;
    }}
    QProgressBar::chunk {{
        background: {theme['accent']};
        border-radius: 4px;
    }}

    /* Tabs */
    QTabWidget::pane {{ border: 1px solid {theme['border']}; border-radius: 8px; }}
    QTabBar::tab {{
        background: transparent; color: {theme['muted']};
        padding: 8px 16px; border: none;
    }}
    QTabBar::tab:selected {{ color: {theme['text']}; border-bottom: 2px solid {theme['accent']}; }}

    /* Menu / status */
    QMenuBar, QStatusBar {{ background: {theme['surface']}; color: {theme['muted']}; }}
    QStatusBar {{ border-top: 1px solid {theme['border']}; }}
    """


DEFAULT_THEME = "dark"


def theme_dict(name: str) -> dict[str, str]:
    return DARK if name == "dark" else LIGHT
