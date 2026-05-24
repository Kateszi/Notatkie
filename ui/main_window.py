import sys
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QSplitter, QTreeWidget, QLineEdit, QToolButton,
                             QFrame, QLabel, QStackedWidget, QHeaderView,
                             QPushButton, QButtonGroup)
from PyQt6.QtGui import QAction

from ui.components.text_editor import PremiumEditor
from ui.components.ribbon_toolbar import RibbonWidget
from utils.logger import logger

class MainWindow(QMainWindow):
    """Główny widok aplikacji Notatkie.
    Pozbawiony logiki biznesowej, zajmuje się tylko rysowaniem UI."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Notatkie")
        
        # Referencje do komponentów
        self.tree_widget: QTreeWidget
        self.text_editor: PremiumEditor
        self.ribbon: RibbonWidget
        self.workspace_stack: QStackedWidget
        self.sidebar_button_group: QButtonGroup
        self.btn_notes: QPushButton
        self.btn_lists: QPushButton
        
        self._init_ui()

    def _init_ui(self) -> None:
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_vbox = QVBoxLayout(central_widget)
        main_vbox.setContentsMargins(0, 0, 0, 0)
        main_vbox.setSpacing(0)
        
        # Ribbon - tymczasowo przekazujemy self jako actions_handler (zostanie przepięte na kontroler)
        self.ribbon = RibbonWidget(self)
        main_vbox.addWidget(self.ribbon)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("border: none; background-color: #444; min-height: 1px; max-height: 1px;")
        main_vbox.addWidget(separator)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_vbox.addLayout(main_layout)

        # Sidebar
        sidebar_frame = self._create_sidebar()
        main_layout.addWidget(sidebar_frame)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(self.splitter)

        # Lewy panel (Drzewko)
        left_panel = self._create_left_panel()
        self.splitter.addWidget(left_panel)

        # Prawy panel (Workspace)
        right_panel = self._create_right_panel()
        self.splitter.addWidget(right_panel)

        # Status Bar
        self.status_bar = self.statusBar()
        self.stats_label = QLabel(" Gotowy | Znaki: 0 | Słowa: 0 ")
        self.status_bar.addWidget(self.stats_label)

        self.cloud_status = QLabel("")
        self.cloud_status.setStyleSheet("margin-right: 15px; font-weight: bold;")
        self.status_bar.addPermanentWidget(self.cloud_status)

    def _create_sidebar(self) -> QFrame:
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("SidebarFrame")
        sidebar_frame.setFixedWidth(80) 
        
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(5, 15, 5, 5)
        sidebar_layout.setSpacing(10)
        sidebar_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        sidebar_layout.addSpacing(5)

        self.btn_notes = QPushButton("📄")
        self.btn_notes.setCheckable(True)
        self.btn_notes.setChecked(True)
        self.btn_notes.setToolTip("Notatki (📄)")
        
        self.btn_lists = QPushButton("📊")
        self.btn_lists.setCheckable(True)
        self.btn_lists.setToolTip("Listy (📊)")
        
        from PyQt6.QtWidgets import QSizePolicy
        for btn in [self.btn_notes, self.btn_lists]:
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            btn.setMinimumHeight(50)
            sidebar_layout.addWidget(btn)
        
        sidebar_layout.addStretch()

        self.sidebar_button_group = QButtonGroup(self)
        self.sidebar_button_group.setExclusive(True)
        self.sidebar_button_group.addButton(self.btn_notes)
        self.sidebar_button_group.addButton(self.btn_lists)

        return sidebar_frame

    def _create_left_panel(self) -> QWidget:
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)

        search_layout = QHBoxLayout()
        self.tree_search_input = QLineEdit()
        self.tree_search_input.setPlaceholderText("Szukaj...")
        self.tree_search_input.setClearButtonEnabled(True)
        search_layout.addWidget(self.tree_search_input)

        self.btn_zoom_in = QToolButton()
        self.btn_zoom_in.setText("+")
        self.btn_zoom_out = QToolButton()
        self.btn_zoom_out.setText("-")
        self.btn_theme_toggle = QToolButton()
        self.btn_theme_toggle.setText("🌙")

        search_layout.addWidget(self.btn_zoom_in)
        search_layout.addWidget(self.btn_zoom_out)
        search_layout.addWidget(self.btn_theme_toggle)
        left_layout.addLayout(search_layout)

        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderLabel("Notatkie")
        self.tree_widget.header().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tree_widget.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree_widget.setIconSize(QSize(20, 20))
        self.tree_widget.setDragEnabled(True)
        self.tree_widget.setAcceptDrops(True)
        self.tree_widget.setDropIndicatorShown(True)
        self.tree_widget.setDragDropMode(QTreeWidget.DragDropMode.InternalMove)
        
        left_layout.addWidget(self.tree_widget)
        return left_panel

    def _create_right_panel(self) -> QWidget:
        right_panel = QWidget()
        self.right_layout = QVBoxLayout(right_panel)
        self.right_layout.setContentsMargins(0, 0, 0, 0)

        self.breadcrumbs_label = QLabel("Wybierz element...")
        self.breadcrumbs_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_layout.addWidget(self.breadcrumbs_label)

        self.workspace_stack = QStackedWidget()
        
        self.text_editor = PremiumEditor()
        self.text_editor.setEnabled(False)
        self.workspace_stack.addWidget(self.text_editor)
        
        self.tables_container = QWidget()
        self.tables_layout = QVBoxLayout(self.tables_container)
        self.tables_layout.setContentsMargins(0, 0, 0, 0)
        self.workspace_stack.addWidget(self.tables_container)

        self.right_layout.addWidget(self.workspace_stack)
        return right_panel
