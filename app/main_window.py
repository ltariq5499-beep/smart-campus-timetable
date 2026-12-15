"""Main desktop window assembling the NUML Faisalabad Blue & White Header and stacked pages."""

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.components.numl_header import NUMLHeader
from app.data.dummy_data import CampusDataStore
from app.icons import get_numl_logo_pixmap
from app.pages.dashboard_page import DashboardPage
from app.pages.class_data_entry_page import ClassDataEntryPage
from app.pages.entered_classes_page import EnteredClassesPage
from app.pages.module_preview_page import ModulePreviewPage
from app.pages.room_change_page import RoomChangePage
from app.pages.timetable_page import TimetableGeneratorPage
from app.theme import APP_STYLESHEET


class MainWindow(QMainWindow):
    """Root desktop window for NUML Smart Campus Management System."""

    _PAGE_CONTEXTS = {
        "dashboard": "NUML University Faisalabad  •  Academic Operations Dashboard (Fall 2026)",
        "class_entry": "NUML University Faisalabad  •  Class & Section Data Entry",
        "entered_classes": "NUML University Faisalabad  •  Entered Classes (DSA Register)",
        "room_change": "NUML University Faisalabad  •  Room Change & Reassignment (Queue & Stack)",
        "teachers": "NUML University Faisalabad  •  Faculty Finder (64 Faculty Members)",
        "classes": "NUML University Faisalabad  •  Classes & Sections (only what you enter)",
        "timetable": "NUML University Faisalabad  •  Timetable (generated from your entered sections)",
        "classrooms": "NUML University Faisalabad  •  Campus Classrooms Inventory (32 Rooms)",
        "settings": "NUML University Faisalabad  •  DSA Engine & Portal Configuration",
    }

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("NUML University Faisalabad — Smart Timetable Management System")
        self.setWindowIcon(QIcon(get_numl_logo_pixmap(52)))
        self.resize(1380, 900)
        self.setMinimumSize(1100, 720)
        self.setStyleSheet(APP_STYLESHEET)

        self.store = CampusDataStore()

        central = QWidget()
        self.setCentralWidget(central)

        root_v = QVBoxLayout(central)
        root_v.setContentsMargins(0, 0, 0, 0)
        root_v.setSpacing(0)

        # Official NUML Faisalabad 3-Tier Blue & White Header + Horizontal Nav
        self.header = NUMLHeader()
        self.header.set_notifications(self.store.notifications)
        root_v.addWidget(self.header)

        # Stacked Content Canvas
        self.stack = QStackedWidget()
        root_v.addWidget(self.stack, stretch=1)

        # Initialize Pages
        self.dashboard_page = DashboardPage(self.store)
        self.class_entry_page = ClassDataEntryPage(self.store)
        self.entered_classes_page = EnteredClassesPage(self.store)
        self.room_change_page = RoomChangePage(self.store)
        self.teachers_page = ModulePreviewPage("teachers", self.store)
        self.classes_page = ModulePreviewPage("classes", self.store)
        self.classrooms_page = ModulePreviewPage("classrooms", self.store)
        self.settings_page = ModulePreviewPage("settings", self.store)
        self.timetable_page = TimetableGeneratorPage(self.store)

        self._pages: dict[str, QWidget] = {
            "dashboard": self.dashboard_page,
            "class_entry": self.class_entry_page,
            "entered_classes": self.entered_classes_page,
            "room_change": self.room_change_page,
            "teachers": self.teachers_page,
            "classes": self.classes_page,
            "classrooms": self.classrooms_page,
            "settings": self.settings_page,
            "timetable": self.timetable_page,
        }

        for page in self._pages.values():
            self.stack.addWidget(page)

        # Wire Signals
        self.header.navigation_requested.connect(self.navigate_to)
        self.header.logout_requested.connect(self._handle_logout)
        self.header.search_changed.connect(self._handle_search)

        self.dashboard_page.navigate_to.connect(self.navigate_to)
        self.class_entry_page.back_requested.connect(lambda: self.navigate_to("dashboard"))
        self.class_entry_page.data_saved.connect(self._on_class_data_saved)
        self.entered_classes_page.back_requested.connect(lambda: self.navigate_to("dashboard"))
        self.entered_classes_page.data_changed.connect(self._on_entered_classes_changed)
        self.room_change_page.back_requested.connect(lambda: self.navigate_to("dashboard"))
        self.room_change_page.data_updated.connect(self._on_data_updated)
        self.timetable_page.back_requested.connect(lambda: self.navigate_to("dashboard"))
        self.timetable_page.data_updated.connect(self._on_data_updated)

        for secondary in (
            self.teachers_page,
            self.classes_page,
            self.classrooms_page,
            self.settings_page,
        ):
            secondary.back_requested.connect(lambda: self.navigate_to("dashboard"))

        self.navigate_to("dashboard")

    def navigate_to(self, key: str) -> None:
        if key not in self._pages:
            return
        self.header.set_active(key)
        self.stack.setCurrentWidget(self._pages[key])
        self.header.set_page_context(
            self._PAGE_CONTEXTS.get(key, "NUML University Faisalabad")
        )
        if key == "dashboard":
            self.dashboard_page.refresh_data()
        elif key == "entered_classes":
            self.entered_classes_page.refresh()
        elif key == "room_change":
            self.room_change_page.refresh_data()
        elif key == "timetable":
            self.timetable_page.refresh_data()
        elif key in ("teachers", "classes", "classrooms", "settings"):
            self._pages[key].refresh()

    def _handle_search(self, query: str) -> None:
        if query.strip() and self.stack.currentWidget() is not self.dashboard_page:
            self.navigate_to("dashboard")
        self.dashboard_page.apply_search(query)

    def _on_data_updated(self) -> None:
        self.dashboard_page.refresh_data()
        self.header.set_notifications(self.store.notifications)

    def _on_class_data_saved(self) -> None:
        """Regenerate the clash-free timetable via the DSA scheduler and refresh dashboard."""
        self.store.regenerate_timetable(
            avoid_teacher_back_to_back=True,
            prefer_dept_wing=True,
            respect_friday_prayer=True,
        )
        self.entered_classes_page.refresh()
        self._on_data_updated()
        self.navigate_to("dashboard")

    def _on_entered_classes_changed(self) -> None:
        """Undo on the register must rebuild the timetable from the remaining sections."""
        self.store.regenerate_timetable(
            avoid_teacher_back_to_back=True,
            prefer_dept_wing=True,
            respect_friday_prayer=True,
        )
        self._on_data_updated()

    def _handle_logout(self) -> None:
        reply = QMessageBox.question(
            self,
            "Logout — NUML Smart Campus",
            "End current Admin Dashboard session and close the portal?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.store.clear_entered_sections()
            self.close()
