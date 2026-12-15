"""Design system tokens, NUML Blue & White color palette, typography, and stylesheets."""

from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import QGraphicsDropShadowEffect, QWidget


class Palette:
    """Official NUML University Faisalabad Blue & White color palette."""

    # NUML Header & Brand Navy
    NUML_TOPBAR_DARK = "#030E1A"
    NAVY_950 = "#041B36"
    NAVY_900 = "#062547"  # Primary NUML Banner Navy
    NAVY_800 = "#0A3361"  # Secondary Nav Bar Navy
    NAVY_700 = "#0E447E"

    # NUML Blue & Sky Blue Accents
    BLUE_600 = "#0077C8"  # Primary NUML Action Blue
    BLUE_500 = "#0095EB"  # NUML Emblem Sky Blue
    BLUE_400 = "#38BDF8"
    BLUE_100 = "#DCEEFF"
    BLUE_50 = "#F0F7FF"

    # Clean White & Ice-Blue Surfaces
    BG_CANVAS = "#F5F8FC"
    SURFACE = "#FFFFFF"
    SURFACE_ALT = "#F8FBFF"
    BORDER = "#D6E2F0"
    BORDER_LIGHT = "#E8F0F9"

    # Typography
    TEXT_PRIMARY = "#062547"
    TEXT_SECONDARY = "#334E68"
    TEXT_MUTED = "#5C738D"
    TEXT_LIGHT = "#8AA0B8"

    # Semantic Status (Clean Blue/White-harmonized indicators)
    GREEN_600 = "#059669"
    GREEN_500 = "#10B981"
    GREEN_100 = "#D1FAE5"
    GREEN_50 = "#ECFDF5"

    ORANGE_600 = "#0077C8"
    ORANGE_500 = "#0A3361"
    ORANGE_50 = "#F0F7FF"

    RED_600 = "#DC2626"
    RED_500 = "#EF4444"
    RED_50 = "#FEF2F2"

    AMBER_600 = "#0077C8"
    AMBER_50 = "#F0F7FF"


FONT_FAMILY = "Segoe UI"


def make_font(size: int = 10, weight: QFont.Weight = QFont.Weight.Normal) -> QFont:
    """Create a crisp application font."""
    font = QFont(FONT_FAMILY, size)
    font.setWeight(weight)
    return font


def apply_card_shadow(
    widget: QWidget,
    blur_radius: int = 22,
    y_offset: int = 5,
    alpha: int = 16,
) -> None:
    """Attach a subtle elevation shadow to standalone leaf card widgets."""
    shadow = QGraphicsDropShadowEffect(widget)
    shadow.setBlurRadius(blur_radius)
    shadow.setOffset(0, y_offset)
    shadow.setColor(QColor(6, 37, 71, alpha))
    widget.setGraphicsEffect(shadow)


APP_STYLESHEET = f"""
QWidget {{
    font-family: "{FONT_FAMILY}", "Inter", "Arial", sans-serif;
    color: {Palette.TEXT_PRIMARY};
}}

QLabel, QCheckBox {{
    background-color: transparent;
}}

QMainWindow {{
    background-color: {Palette.BG_CANVAS};
}}

QScrollArea {{
    border: none;
    background: transparent;
}}

QScrollBar:vertical {{
    background: transparent;
    width: 8px;
    margin: 4px 0 4px 0;
}}

QScrollBar::handle:vertical {{
    background: #B8CBE0;
    border-radius: 4px;
    min-height: 36px;
}}

QScrollBar::handle:vertical:hover {{
    background: #8AA7C7;
}}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {{
    height: 0px;
    background: transparent;
}}

QScrollBar:horizontal {{
    background: transparent;
    height: 8px;
}}

QScrollBar::handle:horizontal {{
    background: #B8CBE0;
    border-radius: 4px;
    min-width: 36px;
}}

QComboBox {{
    background-color: {Palette.SURFACE};
    border: 1px solid {Palette.BORDER};
    border-radius: 9px;
    padding: 7px 12px;
    font-size: 13px;
    color: {Palette.TEXT_PRIMARY};
    min-height: 20px;
}}

QComboBox:hover {{
    border-color: {Palette.BLUE_500};
}}

QComboBox:focus {{
    border-color: {Palette.BLUE_600};
}}

QComboBox::drop-down {{
    border: none;
    width: 24px;
}}

QComboBox QAbstractItemView {{
    background-color: {Palette.SURFACE};
    border: 1px solid {Palette.BORDER};
    border-radius: 8px;
    selection-background-color: {Palette.BLUE_50};
    selection-color: {Palette.BLUE_600};
    outline: none;
    padding: 4px;
}}

QLineEdit, QTextEdit {{
    background-color: {Palette.SURFACE};
    border: 1px solid {Palette.BORDER};
    border-radius: 9px;
    padding: 8px 12px;
    font-size: 13px;
    color: {Palette.TEXT_PRIMARY};
}}

QLineEdit:focus, QTextEdit:focus {{
    border: 1.5px solid {Palette.BLUE_600};
    background-color: {Palette.SURFACE};
}}

QToolTip {{
    background-color: {Palette.NAVY_900};
    color: #FFFFFF;
    border: 1px solid {Palette.BLUE_500};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}
"""
