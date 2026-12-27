from __future__ import annotations

DARK = {
    "bg": "#0b0f14",
    "surface": "#111821",
    "surface2": "#182331",
    "border": "#293647",
    "text": "#e8eef6",
    "muted": "#91a0b2",
    "accent": "#3984f7",
    "accent2": "#70a7ff",
    "success": "#35b879",
    "warning": "#e5ad45",
    "danger": "#ed6a70",
}

LIGHT = {
    "bg": "#f3f6fa",
    "surface": "#ffffff",
    "surface2": "#edf2f8",
    "border": "#d8e0ea",
    "text": "#172333",
    "muted": "#637286",
    "accent": "#1769d2",
    "accent2": "#3984f7",
    "success": "#168653",
    "warning": "#996600",
    "danger": "#c83f4b",
}


def build_qss(theme: dict[str, str]) -> str:
    """Build the shared, accessible application stylesheet for a color theme."""
    return f"""
    QWidget {{
        background: {theme['bg']};
        color: {theme['text']};
        font-size: 13px;
        font-family: "Inter", "Segoe UI", "Ubuntu", sans-serif;
    }}
    QMainWindow, QDialog {{ background: {theme['bg']}; }}
    QLabel {{ background: transparent; }}
    #Muted {{ color: {theme['muted']}; }}

    /* Navigation */
    #Sidebar {{
        background: {theme['surface']};
        border-right: 1px solid {theme['border']};
    }}
    #Sidebar QPushButton {{
        background: transparent;
        color: {theme['muted']};
        text-align: left;
        padding: 11px 16px;
        border: 1px solid transparent;
        border-radius: 8px;
        margin: 3px 9px;
        font-weight: 600;
    }}
    #Sidebar QPushButton:hover {{
        background: {theme['surface2']};
        color: {theme['text']};
    }}
    #Sidebar QPushButton:checked {{
        background: {theme['surface2']};
        color: {theme['accent2']};
        border-left: 3px solid {theme['accent']};
    }}
    #BrandLabel {{
        color: {theme['text']};
        font-size: 17px;
        font-weight: 750;
        padding: 18px 16px 10px;
    }}
    #BrandSub {{
        color: {theme['muted']};
        font-size: 11px;
        padding: 0 16px 14px;
    }}

    /* Surfaces and section headings */
    #Card {{
        background: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 12px;
    }}
    #CardTitle {{
        font-size: 14px;
        font-weight: 700;
        color: {theme['text']};
        padding: 5px 3px;
    }}

    /* Form controls */
    QLineEdit, QPlainTextEdit, QTextEdit, QListWidget, QTableWidget,
    QComboBox, QSpinBox, QDoubleSpinBox {{
        background: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        padding: 8px 10px;
        selection-background-color: {theme['accent']};
    }}
    QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus,
    QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
        border: 1px solid {theme['accent']};
    }}
    QComboBox::drop-down {{ border: 0; width: 24px; }}
    QHeaderView::section {{
        background: {theme['surface2']};
        color: {theme['muted']};
        border: 0;
        padding: 9px;
        font-weight: 700;
    }}
    QTableWidget {{ gridline-color: {theme['border']}; }}
    QTableWidget::item {{ padding: 5px; }}
    QTableWidget::item:selected {{ background: {theme['accent']}; color: white; }}

    /* Buttons */
    QPushButton {{
        background: {theme['surface2']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        padding: 9px 15px;
        font-weight: 600;
    }}
    QPushButton:hover {{ border-color: {theme['accent2']}; }}
    QPushButton:pressed {{ background: {theme['border']}; }}
    QPushButton#Primary {{
        background: {theme['accent']};
        border-color: {theme['accent']};
        color: #ffffff;
    }}
    QPushButton#Primary:hover {{ background: {theme['accent2']}; }}
    QPushButton#Danger {{ color: {theme['danger']}; }}
    QPushButton:disabled {{
        color: {theme['muted']};
        background: {theme['surface2']};
        border-color: {theme['border']};
    }}

    /* Progress and navigation widgets */
    QProgressBar {{
        background: {theme['surface2']};
        border: 0;
        border-radius: 5px;
        min-height: 9px;
        max-height: 9px;
        text-align: center;
        color: transparent;
    }}
    QProgressBar::chunk {{
        background: {theme['accent']};
        border-radius: 5px;
    }}
    QTabWidget::pane {{
        border: 1px solid {theme['border']};
        border-radius: 9px;
        top: -1px;
    }}
    QTabBar::tab {{
        background: transparent;
        color: {theme['muted']};
        padding: 10px 16px;
        border: 0;
    }}
    QTabBar::tab:selected {{
        color: {theme['text']};
        border-bottom: 2px solid {theme['accent']};
        font-weight: 700;
    }}

    /* Menus, tooltips and status */
    QMenuBar, QStatusBar {{
        background: {theme['surface']};
        color: {theme['muted']};
    }}
    QMenuBar::item {{ padding: 7px 10px; background: transparent; }}
    QMenuBar::item:selected, QMenu::item:selected {{
        background: {theme['surface2']};
        color: {theme['text']};
    }}
    QMenu {{
        background: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        padding: 5px;
    }}
    QMenu::item {{ padding: 7px 24px 7px 10px; border-radius: 5px; }}
    QToolTip {{
        background: {theme['surface']};
        color: {theme['text']};
        border: 1px solid {theme['border']};
        padding: 6px 8px;
        border-radius: 6px;
    }}
    QStatusBar {{ border-top: 1px solid {theme['border']}; }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {theme['border']};
        min-height: 24px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
    """


DEFAULT_THEME = "dark"


def theme_dict(name: str) -> dict[str, str]:
    return DARK if name == "dark" else LIGHT
