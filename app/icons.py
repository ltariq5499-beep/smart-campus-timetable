"""Custom crisp vector SVG icons and NUML University Faisalabad emblem."""

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer


_ICONS: dict[str, str] = {
    "dashboard": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="7" height="9" rx="2"/>
            <rect x="14" y="3" width="7" height="5" rx="2"/>
            <rect x="14" y="12" width="7" height="9" rx="2"/>
            <rect x="3" y="16" width="7" height="5" rx="2"/>
        </svg>
    """,
    "timetable": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="4" width="18" height="17" rx="2.5"/>
            <path d="M16 2v4M8 2v4M3 10h18M8 14h2M14 14h2M8 18h2M14 18h2"/>
        </svg>
    """,
    "room_change": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M16 3l4 4-4 4"/>
            <path d="M20 7H9a4 4 0 0 0-4 4"/>
            <path d="M8 21l-4-4 4-4"/>
            <path d="M4 17h11a4 4 0 0 0 4-4"/>
        </svg>
    """,
    "teachers": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
            <circle cx="9" cy="7" r="4"/>
            <path d="M22 21v-2a4 4 0 0 0-3-3.87"/>
            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
        </svg>
    """,
    "classes": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/>
            <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>
        </svg>
    """,
    "classrooms": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M3 21h18"/>
            <path d="M5 21V7l7-4 7 4v14"/>
            <path d="M9 21v-4h6v4"/>
            <path d="M9 10h.01M15 10h.01M9 14h.01M15 14h.01"/>
        </svg>
    """,
    "settings": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
        </svg>
    """,
    "logout": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
            <polyline points="16 17 21 12 16 7"/>
            <line x1="21" y1="12" x2="9" y2="12"/>
        </svg>
    """,
    "search": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="7"/>
            <path d="M21 21l-4.35-4.35"/>
        </svg>
    """,
    "bell": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
            <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
        </svg>
    """,
    "calendar": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="4" width="18" height="18" rx="2"/>
            <line x1="16" y1="2" x2="16" y2="6"/>
            <line x1="8" y1="2" x2="8" y2="6"/>
            <line x1="3" y1="10" x2="21" y2="10"/>
        </svg>
    """,
    "clock": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="9"/>
            <polyline points="12 7 12 12 15.5 14"/>
        </svg>
    """,
    "check_circle": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
            <polyline points="22 4 12 14.01 9 11.01"/>
        </svg>
    """,
    "arrow_right": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="5" y1="12" x2="19" y2="12"/>
            <polyline points="12 5 19 12 12 19"/>
        </svg>
    """,
    "sparkles": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/>
            <path d="M5 19l.9 2.1L8 22l-2.1.9L5 25l-.9-2.1L2 22l2.1-.9z" transform="translate(0 -3)"/>
        </svg>
    """,
    "chevron_down": """
        <svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="6 9 12 15 18 9"/>
        </svg>
    """,
}


def render_svg_pixmap(svg_markup: str, size: int = 20, scale: int = 2) -> QPixmap:
    """Render an inline SVG string into a crisp high-DPI QPixmap."""
    px_size = size * scale
    pixmap = QPixmap(px_size, px_size)
    pixmap.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(svg_markup.encode("utf-8")))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(scale)
    return pixmap


def get_icon_pixmap(name: str, color: str = "#FFFFFF", size: int = 20) -> QPixmap:
    """Get a crisp QPixmap for a named icon."""
    template = _ICONS.get(name, _ICONS["dashboard"])
    return render_svg_pixmap(template.format(color=color), size=size)


def get_icon(name: str, color: str = "#FFFFFF", size: int = 20) -> QIcon:
    """Get a QIcon for a named icon."""
    return QIcon(get_icon_pixmap(name, color=color, size=size))


def get_numl_logo_pixmap(size: int = 52) -> QPixmap:
    """Render the authentic circular NUML University Faisalabad emblem."""
    svg = """
    <svg viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- Outer Royal Navy Seal Ring -->
        <circle cx="32" cy="32" r="30" fill="#0B2E8A" stroke="#FFFFFF" stroke-width="1.6"/>
        <circle cx="32" cy="32" r="21.5" fill="#0095EB" stroke="#FFFFFF" stroke-width="1.5"/>
        <!-- Subtle circular ring accents & bottom star -->
        <path d="M12 24 A22 22 0 0 1 52 24" stroke="#DCEEFF" stroke-width="1.1" stroke-dasharray="2.5 2.5" fill="none"/>
        <polygon points="32,53.5 33.1,56.2 36,56.2 33.7,57.8 34.5,60.5 32,58.9 29.5,60.5 30.3,57.8 28,56.2 30.9,56.2"
                 fill="#FFFFFF"/>
        <!-- Golden Twin Figures / Book Motif -->
        <path d="M21 20 C24 19 28 21 31 24 L27 29 L21 27 Z" fill="#FACC15"/>
        <path d="M43 20 C40 19 36 21 33 24 L37 29 L43 27 Z" fill="#FACC15"/>
        <circle cx="23.5" cy="18" r="2.2" fill="#FACC15"/>
        <circle cx="40.5" cy="18" r="2.2" fill="#FACC15"/>
        <path d="M24 27.5 Q32 30.5 40 27.5" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" fill="none"/>
        <!-- Bold White NUML Monogram -->
        <text x="32" y="42.5" text-anchor="middle" fill="#FFFFFF"
              font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="800" letter-spacing="0.4">NUML</text>
    </svg>
    """
    return render_svg_pixmap(svg, size=size)
