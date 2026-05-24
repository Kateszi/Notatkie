from PyQt6.QtCore import QObject, Qt, QTimer
from PyQt6.QtWidgets import QApplication, QTreeWidget, QTreeWidgetItem, QLabel

from ui.main_window import MainWindow
from core.notebook_service import NotebookService
from utils.logger import logger
from utils.helpers import NotebookHelper

from tree_logic import TreeLogic
from table_logic import TableLogic
from editor_logic import EditorTextLogic
from ui_actions import NotepadActions

class MainController(QObject, TreeLogic, TableLogic, EditorTextLogic, NotepadActions):
    """Główny kontroler łączący widok z modelem biznesowym (MVC).
    Dziedziczy z mixinów, by udostępniać ich metody."""

    def __init__(self, view: MainWindow, notebook_service: NotebookService):
        super().__init__()
        self.view = view
        self.model = notebook_service
        self.service = notebook_service
        
        # Konfiguracja ról w drzewie
        self.USER_ROLE_CONTENT = Qt.ItemDataRole.UserRole
        self.USER_ROLE_ICON = Qt.ItemDataRole.UserRole + 1
        self.USER_ROLE_TYPE = Qt.ItemDataRole.UserRole + 2
        self.USER_ROLE_DESIGN = Qt.ItemDataRole.UserRole + 3

        # Atrybuty dla mixinów
        self.current_item = None
        self.is_loading = False
        self.is_switching_items = False
        self.is_closing = False
        self.is_dark_mode = False
        self.search_dialog = None
        self.save_timer = QTimer()
        self.save_timer.timeout.connect(self.save_notebook)

        self._map_view_components()
        self._connect_signals()
        
        # Pobieramy wstępne dane z chmury
        self._load_initial_data()

    def _map_view_components(self) -> None:
        """Mapuje zmienne UI z widoku (MainWindow) na self (Controller),
        aby stare mixiny (TreeLogic, itd.) mogły na nich operować."""
        self.tree_widget = self.view.tree_widget
        self.text_editor = self.view.text_editor
        self.workspace_stack = self.view.workspace_stack
        self.tables_container = self.view.tables_container
        self.tables_layout = self.view.tables_layout
        self.btn_notes = self.view.btn_notes
        self.btn_lists = self.view.btn_lists
        self.btn_zoom_in = self.view.btn_zoom_in
        self.btn_zoom_out = self.view.btn_zoom_out
        self.btn_theme_toggle = self.view.btn_theme_toggle
        self.tree_search_input = self.view.tree_search_input
        self.breadcrumbs_label = self.view.breadcrumbs_label
        self.stats_label = self.view.stats_label
        self.cloud_status = self.view.cloud_status
        
        # Ribbon mapowanie
        self.view.ribbon.actions_handler = self
        self.bold_action = self.view.ribbon.btn_bold
        self.italic_action = self.view.ribbon.btn_italic
        self.underline_action = self.view.ribbon.btn_under
        self.strikethrough_action = self.view.ribbon.btn_strike

        # TableLogic wymaga total_price_label
        self.total_price_label = QLabel()
        self.view.right_layout.addWidget(self.total_price_label)
        self.total_price_label.setVisible(False)
        self.total_price_label.setStyleSheet("font-size: 14px; font-weight: bold; margin: 5px;")

    def _connect_signals(self) -> None:
        """Łączy sygnały z widoku oraz serwisu z metodami kontrolera."""
        self.btn_theme_toggle.clicked.connect(self.toggle_theme)
        
        # Drzewo
        self.tree_widget.currentItemChanged.connect(self.on_item_changed)
        
        # Przyciski sidebar
        self.btn_notes.clicked.connect(self.switch_to_notes_view)
        self.btn_lists.clicked.connect(self.switch_to_lists_view)

        # Wyszukiwarka drzewa
        self.tree_search_input.textChanged.connect(self.filter_tree)
        
        # Service
        self.service.load_finished.connect(self.on_load_finished)
        self.service.save_finished.connect(self.on_save_finished)
        
        # Zdarzenie zamknięcia okna
        self.view.closeEvent = self.closeEvent

    # --- Bridge Methods for UI Actions ---
    def width(self): return self.view.width()
    def height(self): return self.view.height()
    def pos(self): return self.view.pos()
    def resize(self, w, h): self.view.resize(w, h)
    def move(self, x, y): self.view.move(x, y)
    
    @property
    def splitter(self): return self.view.splitter

    def show_toast(self, title, message, success=True):
        """Zastępuje metodę z NotepadActions, przekazując widok jako rodzica."""
        from dialogs import ToastNotification
        self.toast = ToastNotification(self.view, title, message, success)
        self.toast.show()

    def toggle_editor_tools(self, state, is_note=True):
        """Metoda Ribbon/Toolbar do przełączania aktywnych zakładek/stanu."""
        from ui_bars import UIBarsMixin
        UIBarsMixin.toggle_editor_tools(self, state, is_note)

    def _load_initial_data(self) -> None:
        # Wczytanie konfiguracji z pliku
        config = self.service.load_config()
        if config:
            self.resize(config.width, config.height)
            self.move(config.x, config.y)
            self.splitter.setSizes(config.split)
            
        self.cloud_status.setText("☁️ Pobieranie danych...")
        self.load_notebook()

    def closeEvent(self, event) -> None:
        """Wywoływane gdy okno się zamyka."""
        logger.info("Zamykanie okna - zapis danych.")
        self.is_closing = True
        from core.entities import AppConfig
        conf = AppConfig(
            width=self.width(),
            height=self.height(),
            x=self.pos().x(),
            y=self.pos().y(),
            split=self.splitter.sizes(),
            dark_mode=self.is_dark_mode
        )
        self.service.save_config(conf)
        self.save_notebook()
        if hasattr(self.service, 'wait_for_save'):
            self.service.wait_for_save()
        if self.search_dialog: 
            self.search_dialog.close()
        event.accept()
