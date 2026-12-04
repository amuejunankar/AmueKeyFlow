"""Design tokens, fonts and the global Qt stylesheet for Amue KeyFlow.

The visual language is deliberately quiet, in the spirit of recent macOS apps:
flat surfaces, hairline separators, rounded corners, one accent colour and a
single type scale.  Nothing glows, nothing is translucent enough to smear text,
and every control uses the same 8px radius.
"""

from __future__ import annotations

from PySide6.QtGui import QColor, QFont, QFontDatabase

from app.constants import ACCENTS, RESOURCE_DIR

_DARK = {
    "is_dark": True,
    "bg": "#131314",
    "bg2": "#131314",
    "bg3": "#131314",
    "panel": "#1E1F20",
    "panel_alt": "#252628",
    "card": "#1E1F20",
    "card_hover": "#282A2C",
    "sidebar": "#1E1F20",
    "surface": "#282A2C",
    "surface_hover": "#333537",
    "white": "#FFFFFF",
    "sidebar_alpha": 0,
    "card_alpha": 255,
    "card_hover_alpha": 255,
    "border_alpha": 30,
    "border_strong_alpha": 58,
    "input_alpha": 26,
    "text": "#E3E3E3",
    "muted": "#9AA0A6",
    "faint": "#6B7280",
    "accent_text": "#FFFFFF",
    "success": "#81C995",
    "warning": "#FDD663",
    "danger": "#F28B82",
    "info": "#8AB4F8",
    "shadow_alpha": 140,
    "scroll_alpha": 42,
    "popup": "#282A2C",
    "popup_border_alpha": 48,
}

_LIGHT = {
    "is_dark": False,
    "bg": "#F6F8FC",
    "bg2": "#F6F8FC",
    "bg3": "#F6F8FC",
    "panel": "#FFFFFF",
    "panel_alt": "#F1F3F4",
    "card": "#FFFFFF",
    "card_hover": "#F8FAFD",
    "sidebar": "#FFFFFF",
    "surface": "#FFFFFF",
    "surface_hover": "#F1F3F4",
    "white": "#1F1F1F",
    "sidebar_alpha": 0,
    "card_alpha": 255,
    "card_hover_alpha": 255,
    "border_alpha": 26,
    "border_strong_alpha": 54,
    "input_alpha": 20,
    "text": "#1F1F1F",
    "muted": "#5F6368",
    "faint": "#9AA0A6",
    "accent_text": "#FFFFFF",
    "success": "#1E8E3E",
    "warning": "#B06000",
    "danger": "#D93025",
    "info": "#1A73E8",
    "shadow_alpha": 30,
    "scroll_alpha": 46,
    "popup": "#FFFFFF",
    "popup_border_alpha": 44,
}

#: Named themes.  ``kind`` picks the base palette and ``colors`` overrides it, so
#: a new look is a handful of colour values rather than a second palette.
THEMES: dict[str, dict] = {
    "dark": {"label": "Graphite", "kind": "dark", "colors": {}},
    "light": {"label": "Daylight", "kind": "light", "colors": {}},
    "midnight": {
        "label": "Midnight",
        "kind": "dark",
        "colors": {
            "bg": "#0F1424",
            "panel": "#151B2E",
            "panel_alt": "#1B2237",
            "card": "#161C2E",
            "card_hover": "#1E2539",
            "sidebar": "#12182A",
            "surface": "#1F273D",
            "surface_hover": "#29324C",
            "text": "#E9EEFF",
            "muted": "#95A0C0",
            "faint": "#68718C",
            "popup": "#181F33",
        },
    },
    "nord": {
        "label": "Nord",
        "kind": "dark",
        "colors": {
            "bg": "#222831",
            "panel": "#293039",
            "panel_alt": "#313945",
            "card": "#293039",
            "card_hover": "#323A46",
            "sidebar": "#262D36",
            "surface": "#313945",
            "surface_hover": "#3B4453",
            "text": "#EDF0F5",
            "muted": "#A6B0C0",
            "faint": "#77818F",
            "popup": "#2D3540",
            "success": "#A3BE8C",
            "warning": "#EBCB8B",
            "danger": "#BF616A",
            "info": "#81A1C1",
        },
    },
    "sand": {
        "label": "Sand",
        "kind": "light",
        "colors": {
            "bg": "#F6F1E9",
            "panel": "#FFFCF7",
            "panel_alt": "#F1EAE0",
            "card": "#FFFCF7",
            "card_hover": "#FBF5EC",
            "sidebar": "#EFE7DA",
            "surface": "#FFFCF7",
            "surface_hover": "#F4ECE0",
            "text": "#2B2520",
            "muted": "#7A6E60",
            "faint": "#B2A695",
            "popup": "#FFFCF7",
        },
    },
    "carbon": {
        "label": "Carbon",
        "kind": "dark",
        "colors": {
            "bg": "#17181A",
            "panel": "#1D1F22",
            "panel_alt": "#24272B",
            "card": "#1C1E21",
            "card_hover": "#25282C",
            "sidebar": "#1A1C1F",
            "surface": "#24272B",
            "surface_hover": "#2E3237",
            "text": "#F3F4F5",
            "muted": "#9AA0A6",
            "faint": "#6B7177",
            "popup": "#212327",
        },
    },
    "ocean": {
        "label": "Ocean",
        "kind": "dark",
        "colors": {
            "bg": "#0B1B22",
            "panel": "#10242D",
            "panel_alt": "#14303B",
            "card": "#112630",
            "card_hover": "#173541",
            "sidebar": "#0E2029",
            "surface": "#17323D",
            "surface_hover": "#1F404D",
            "text": "#E6F4F8",
            "muted": "#8FB3BF",
            "faint": "#5E7F8C",
            "popup": "#132932",
            "success": "#34D399",
            "warning": "#FBBF24",
            "danger": "#FB7185",
            "info": "#38BDF8",
        },
    },
    "forest": {
        "label": "Forest",
        "kind": "dark",
        "colors": {
            "bg": "#10160F",
            "panel": "#161E15",
            "panel_alt": "#1C261B",
            "card": "#151D14",
            "card_hover": "#1E291C",
            "sidebar": "#131A12",
            "surface": "#1F2A1D",
            "surface_hover": "#293828",
            "text": "#ECF3E8",
            "muted": "#9DB199",
            "faint": "#6E8069",
            "popup": "#182116",
            "success": "#86C27A",
            "warning": "#D9B36B",
            "danger": "#E06C75",
            "info": "#7FB0C9",
        },
    },
    "plum": {
        "label": "Plum",
        "kind": "dark",
        "colors": {
            "bg": "#17131C",
            "panel": "#1E1826",
            "panel_alt": "#251E31",
            "card": "#1D1725",
            "card_hover": "#262030",
            "sidebar": "#1A1521",
            "surface": "#2A2238",
            "surface_hover": "#342A45",
            "text": "#F1EBFA",
            "muted": "#B3A3C7",
            "faint": "#7C6E8F",
            "popup": "#221B2C",
            "success": "#5BD6A2",
            "warning": "#F2C14E",
            "danger": "#FF6B81",
            "info": "#9B8CFF",
        },
    },
    "mint": {
        "label": "Mint",
        "kind": "light",
        "colors": {
            "bg": "#F2F6F3",
            "panel": "#FFFFFF",
            "panel_alt": "#E9F1EC",
            "card": "#FFFFFF",
            "card_hover": "#F6FBF8",
            "sidebar": "#E5EEE8",
            "surface": "#FFFFFF",
            "surface_hover": "#EEF6F1",
            "text": "#17241D",
            "muted": "#64786B",
            "faint": "#A6B8AB",
            "popup": "#FFFFFF",
            "success": "#12A150",
            "warning": "#B45309",
            "danger": "#DC2626",
            "info": "#0E7490",
        },
    },
    "blush": {
        "label": "Blush",
        "kind": "light",
        "colors": {
            "bg": "#FBF3F4",
            "panel": "#FFFFFF",
            "panel_alt": "#F7E9EC",
            "card": "#FFFFFF",
            "card_hover": "#FCF5F6",
            "sidebar": "#F5E6E9",
            "surface": "#FFFFFF",
            "surface_hover": "#FAEFF1",
            "text": "#2A1D20",
            "muted": "#7E6A6E",
            "faint": "#C0A9AE",
            "popup": "#FFFFFF",
            "success": "#15803D",
            "warning": "#B45309",
            "danger": "#E5484D",
            "info": "#2563EB",
        },
    },
}

_state: dict = {**_DARK, "accent": ACCENTS["violet"], "theme_name": "dark"}

#: Set by :func:`load_fonts`; used where a face is chosen outside the stylesheet.
BODY_FAMILY = "Plus Jakarta Sans"
DISPLAY_FAMILY = "Plus Jakarta Sans"


def rgba(hex_color: str, alpha: float | int) -> str:
    """CSS ``rgba(...)`` string from a hex colour and 0-255 alpha."""
    c = QColor(hex_color)
    a = alpha if isinstance(alpha, float) and alpha <= 1 else float(alpha) / 255.0
    return f"rgba({c.red()}, {c.green()}, {c.blue()}, {a:.3f})"


def color(hex_color: str, alpha: float | int = 255) -> QColor:
    c = QColor(hex_color)
    a = int(round(alpha * 255)) if isinstance(alpha, float) and alpha <= 1 else int(alpha)
    c.setAlpha(max(0, min(255, a)))
    return c


def palette() -> dict:
    return _state


def accent() -> dict:
    return _state["accent"]


def theme_options() -> list[tuple[str, str]]:
    """``(label, key)`` pairs for the theme picker, in display order."""
    options = [(spec["label"], key) for key, spec in THEMES.items()]
    options.append(("Follow Windows", "system"))
    return options


def preview_colors(theme_name: str, system_is_dark: bool = True) -> dict:
    """Merged colours for a theme without touching the live palette.

    Used by the theme picker so a tile can show a mini preview of a look the
    user has not applied.
    """
    if theme_name == "system":
        return dict(_DARK if system_is_dark else _LIGHT)
    spec = THEMES.get(theme_name, THEMES["dark"])
    base = dict(_DARK if spec["kind"] == "dark" else _LIGHT)
    base.update(spec["colors"])
    return base


def apply_appearance(theme_name: str, accent_name: str, system_is_dark: bool = True) -> None:
    global _state
    base = preview_colors(theme_name, system_is_dark)
    base["accent"] = ACCENTS.get(accent_name, ACCENTS["violet"])
    base["theme_name"] = theme_name
    _state.clear()
    _state.update(base)


FONT_STACK = (
    '"Plus Jakarta Sans", "Inter", "Segoe UI Variable Text", "Segoe UI", "Noto Sans", sans-serif'
)


def load_fonts() -> str:
    """Register bundled fonts and return the UI font family."""
    global BODY_FAMILY, DISPLAY_FAMILY
    font_dir = RESOURCE_DIR / "fonts"
    loaded: list[str] = []
    if font_dir.exists():
        for path in sorted(font_dir.glob("*.ttf")):
            font_id = QFontDatabase.addApplicationFont(str(path))
            if font_id >= 0:
                loaded.extend(QFontDatabase.applicationFontFamilies(font_id))
    available = QFontDatabase.families()
    chosen = QFont().family()
    for candidate in ("Plus Jakarta Sans", *loaded, "Inter", "Segoe UI Variable Text", "Segoe UI"):
        if candidate in available:
            chosen = candidate
            break
    BODY_FAMILY = chosen
    DISPLAY_FAMILY = chosen
    return chosen


def base_font(family: str, size: int = 10, weight: QFont.Weight = QFont.Normal) -> QFont:
    font = QFont(family)
    font.setPointSize(size)
    font.setWeight(weight)
    font.setHintingPreference(QFont.PreferFullHinting)
    return font


def display_font(size: float, weight: QFont.Weight = QFont.DemiBold) -> QFont:
    """Slightly tighter, heavier face for titles and big numbers."""
    font = QFont(DISPLAY_FAMILY)
    font.setPointSizeF(size)
    font.setWeight(weight)
    font.setLetterSpacing(QFont.AbsoluteSpacing, -0.2)
    return font


def stylesheet() -> str:
    p = _state
    accent_color = p["accent"]["primary"]
    accent2 = p["accent"]["secondary"]
    text = p["text"]
    muted = p["muted"]
    border = rgba(p["white"], p["border_alpha"])
    border_strong = rgba(p["white"], p["border_strong_alpha"])
    surface = p["surface"]
    popup = p["popup"]
    return f"""
* {{
    font-family: {FONT_STACK};
    outline: none;
}}
QWidget {{
    color: {text};
    font-size: 13px;
}}
QMainWindow, QDialog, #WindowRoot {{
    background: {p["bg"]};
}}
#WindowRoot {{
    background: {p["bg"]};
}}
QToolTip {{
    background: {popup};
    color: {text};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 12px;
}}
QLabel {{
    background: transparent;
}}
QLabel#PageTitle {{
    font-size: 23px;
    font-weight: 700;
}}
QLabel#PageSubtitle, QLabel[muted="true"] {{
    color: {muted};
    font-size: 13px;
}}
QLabel#CardTitle {{
    font-size: 14px;
    font-weight: 600;
}}
QLabel#SectionTitle {{
    font-size: 11px;
    font-weight: 700;
    color: {muted};
}}
QLabel#StatValue {{
    font-size: 27px;
    font-weight: 700;
}}
QLabel#BrandName {{
    font-size: 14.5px;
    font-weight: 700;
}}
QLabel#BrandSub {{
    font-size: 10px;
    color: {muted};
}}
QLabel#EmptyTitle {{
    font-size: 15px;
    font-weight: 600;
}}
QLabel#FieldLabel {{
    font-size: 11.5px;
    font-weight: 600;
    color: {muted};
}}
QLabel#Hint {{
    color: {muted};
    font-size: 11.5px;
}}
QLabel#StatusTitle {{
    color: {text};
    font-size: 10.5px;
    font-weight: 600;
}}
QLabel#StatusSub {{
    color: {muted};
    font-size: 9.5px;
}}

QPushButton {{
    background: {surface};
    color: {text};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 9px 16px;
    font-size: 12.5px;
    font-weight: 500;
}}
QPushButton:hover {{
    background: {p["surface_hover"]};
}}
QPushButton:pressed {{
    background: {rgba(p["white"], 34)};
}}
QPushButton:disabled {{
    color: {p["faint"]};
    background: transparent;
    border: 1px solid {border};
}}
QPushButton#QuickJump {{
    background: {rgba(p["white"], p["input_alpha"])};
    border: 1px solid {border};
    color: {muted};
    text-align: left;
    padding: 9px 12px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#QuickJump:hover {{
    color: {text};
    border: 1px solid {border_strong};
    background: {p["surface_hover"]};
}}
QPushButton#QuickJump:pressed {{
    background: {rgba(accent_color, 40)};
}}
QPushButton[variant="primary"] {{
    background: {accent_color};
    color: {p["accent_text"]};
    border: none;
    padding: 9px 16px;
    font-weight: 600;
}}
QPushButton[variant="primary"]:hover {{
    background: {accent2};
}}
QPushButton[variant="primary"]:pressed {{
    background: {accent_color};
}}
QPushButton[variant="danger"] {{
    color: {p["danger"]};
    background: transparent;
    border: 1px solid {rgba(p["danger"], 110)};
}}
QPushButton[variant="danger"]:hover {{
    background: {rgba(p["danger"], 30)};
}}
QPushButton[variant="ghost"] {{
    background: transparent;
    border: 1px solid {border};
    color: {muted};
}}
QPushButton[variant="ghost"]:hover {{
    color: {text};
    background: {p["surface_hover"]};
}}
QPushButton[variant="segment"] {{
    background: transparent;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 6px 12px;
    color: {muted};
    font-size: 12px;
}}
QPushButton[variant="segment"]:hover {{
    color: {text};
    background: {p["surface_hover"]};
}}
QPushButton[variant="segment"]:checked {{
    color: {text};
    background: {surface};
    border: 1px solid {border};
}}
QPushButton[variant="link"] {{
    background: transparent;
    border: none;
    color: {accent_color};
    padding: 3px 4px;
}}
QPushButton[variant="link"]:hover {{
    color: {accent2};
}}
QPushButton[variant="window"] {{
    background: transparent;
    border: none;
    border-radius: 6px;
    padding: 0px;
}}
QPushButton[variant="window"]:hover {{
    background: {p["surface_hover"]};
}}
QPushButton[variant="close"]:hover {{
    background: {rgba(p["danger"], 210)};
}}

QLineEdit, QPlainTextEdit, QTextEdit {{
    background: {surface};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 10px 12px;
    selection-background-color: {accent_color};
    selection-color: {p["accent_text"]};
}}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus {{
    border: 1px solid {rgba(accent_color, 200)};
}}
QLineEdit:disabled, QPlainTextEdit:disabled {{
    color: {p["faint"]};
}}
QComboBox {{
    background: {surface};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 9px 12px;
    min-height: 18px;
}}
QComboBox:hover {{
    border: 1px solid {border_strong};
}}
QComboBox:focus {{
    border: 1px solid {rgba(accent_color, 200)};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox::down-arrow {{
    image: none;
    width: 0px;
}}
QComboBox QAbstractItemView {{
    background: {popup};
    color: {text};
    border: 1px solid {border};
    border-radius: 8px;
    padding: 5px;
    selection-background-color: {rgba(accent_color, 60)};
    selection-color: {text};
    outline: none;
}}
QComboBox QAbstractItemView::item {{
    padding: 6px 9px;
    border-radius: 5px;
    min-height: 20px;
}}

QSpinBox {{
    background: {surface};
    border: 1px solid {border};
    border-radius: 10px;
    padding: 9px 11px;
    min-height: 18px;
}}
QSpinBox:focus {{
    border: 1px solid {rgba(accent_color, 200)};
}}
QSpinBox::up-button, QSpinBox::down-button {{
    width: 16px;
    border: none;
    background: transparent;
}}
QSpinBox::up-arrow, QSpinBox::down-arrow {{
    image: none;
    width: 0px;
}}

QCheckBox {{
    spacing: 8px;
    color: {text};
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border-radius: 5px;
    border: 1px solid {border_strong};
    background: {surface};
}}
QCheckBox::indicator:hover {{
    border: 1px solid {accent_color};
}}
QCheckBox::indicator:checked {{
    background: {accent_color};
    border: 1px solid {accent_color};
}}

QScrollArea {{
    background: transparent;
    border: none;
}}
QScrollArea > QWidget > QWidget {{
    background: transparent;
}}
QScrollBar:vertical {{
    background: transparent;
    width: 12px;
    margin: 2px 0px 2px 0px;
}}
QScrollBar::handle:vertical {{
    background: {rgba(p["white"], p["scroll_alpha"])};
    min-height: 30px;
    border-radius: 6px;
    margin: 2px;
}}
QScrollBar::handle:vertical:hover {{
    background: {rgba(p["white"], p["scroll_alpha"] + 28)};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
    height: 0px;
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 11px;
}}
QScrollBar::handle:horizontal {{
    background: {rgba(p["white"], p["scroll_alpha"])};
    min-width: 30px;
    border-radius: 6px;
    margin: 2px;
}}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
    background: transparent;
    width: 0px;
}}

QMenu {{
    background: {popup};
    color: {text};
    border: 1px solid {border};
    border-radius: 12px;
    padding: 6px;
}}
QMenu::item {{
    padding: 9px 24px 9px 12px;
    border-radius: 8px;
}}
QMenu::item:selected {{
    background: {rgba(accent_color, 60)};
}}
QMenu::separator {{
    height: 1px;
    background: {border};
    margin: 5px 8px;
}}

QTabWidget::pane {{
    border: none;
    background: transparent;
}}
QTabBar::tab {{
    background: transparent;
    color: {muted};
    padding: 8px 14px;
    border-radius: 9px;
}}
QTabBar::tab:selected {{
    color: {text};
    background: {surface};
}}

QListWidget {{
    background: transparent;
    border: none;
    outline: none;
}}
QListWidget::item {{
    padding: 8px 10px;
    border-radius: 8px;
}}
QListWidget::item:selected {{
    background: {rgba(accent_color, 50)};
    color: {text};
}}
QListWidget::item:hover {{
    background: {p["surface_hover"]};
}}
QListWidget#ToolRail {{
    background: {rgba(p["white"], 18 if p["is_dark"] else 28)};
    border: 1px solid {border};
    border-radius: 16px;
    padding: 8px;
}}
QListWidget#ToolRail::item {{
    color: {muted};
    font-size: 13px;
    padding: 8px 10px;
    margin: 1px 0px;
    border-radius: 10px;
}}
QListWidget#ToolRail::item:hover {{
    color: {text};
    background: {rgba(p["white"], 22)};
}}
QListWidget#ToolRail::item:selected {{
    color: {text};
    background: {rgba(accent_color, 52)};
    font-weight: 600;
}}
QListWidget#PaletteList::item {{
    padding: 0px;
    margin: 1px 0px;
    border-radius: 7px;
}}
QListWidget#PaletteList::item:selected {{
    background: {rgba(accent_color, 52)};
}}

QFrame#Separator {{
    background: {border};
    max-height: 1px;
    border: none;
}}
QFrame#VSeparator {{
    background: {border};
    max-width: 1px;
    border: none;
}}
#Toast {{
    background: {popup};
    border: 1px solid {border};
    border-radius: 12px;
}}
#ErrorBanner {{
    background: {rgba(p["danger"], 22)};
    border: 1px solid {rgba(p["danger"], 60)};
    border-radius: 9px;
}}
#WarnBanner {{
    background: {rgba(p["warning"], 20)};
    border: 1px solid {rgba(p["warning"], 60)};
    border-radius: 9px;
}}
#InfoBanner {{
    background: {rgba(accent_color, 20)};
    border: 1px solid {rgba(accent_color, 55)};
    border-radius: 9px;
}}
#RecordingPanel {{
    background: {rgba(p["danger"], 18)};
    border: 1px solid {rgba(p["danger"], 60)};
    border-radius: 10px;
}}
#DialogSheet {{
    background: {p["panel"]};
    border: 1px solid {border};
    border-radius: 16px;
}}
QProgressBar {{
    background: {p["panel_alt"]};
    border: none;
    border-radius: 3px;
    height: 5px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    border-radius: 3px;
    background: {accent_color};
}}
"""


def key_popup_stylesheet() -> str:
    """Stylesheet for the searchable key picker's completion list.

    ``QCompleter`` shows a top-level ``QListView`` that is not matched by the
    ``QComboBox QAbstractItemView`` rules, so without this it falls back to the
    system palette and looks dark (with a near-invisible selection) even in the
    light theme.
    """
    p = _state
    accent_color = p["accent"]["primary"]
    return f"""
QListView {{
    background: {p["popup"]};
    color: {p["text"]};
    border: 1px solid {rgba(p["white"], p["popup_border_alpha"])};
    border-radius: 8px;
    padding: 5px;
    outline: none;
    selection-background-color: {rgba(accent_color, 70)};
    selection-color: {p["text"]};
}}
QListView::item {{
    padding: 6px 9px;
    border-radius: 5px;
    min-height: 20px;
}}
QListView::item:hover {{
    background: {p["surface_hover"]};
}}
QListView::item:selected {{
    background: {rgba(accent_color, 70)};
    color: {p["text"]};
}}
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 0px;
}}
QScrollBar::handle:vertical {{
    background: {rgba(p["white"], p["scroll_alpha"])};
    border-radius: 4px;
    min-height: 24px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
"""
