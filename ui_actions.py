# plik: ui_actions.py — Mixin z bazową logiką UI (Workspace, Chmura, Motywy) - Wersja MVC
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtWidgets import (QApplication, QFileDialog, QStackedWidget,
                             QWidget, QVBoxLayout, QHBoxLayout, QFrame,
                             QPushButton, QSizePolicy, QButtonGroup, QLabel)
from PyQt6.QtGui import QTextDocument
from PyQt6.QtPrintSupport import QPrinter

import themes
from utils.helpers import NotebookHelper
from dialogs import ToastNotification

class NotepadActions:
    """Mixin: Podstawowa infrastruktura UI - workspace, chmura, motywy, PDF."""

    # ==========================================
    # WORKSPACE — przełączanie widoków
    # ==========================================

    def setup_workspace(self):
        self.workspace_stack = QStackedWidget()
        self.workspace_stack.addWidget(self.text_editor)
        
        self.tables_container = QWidget()
        self.tables_layout = QVBoxLayout(self.tables_container)
        self.tables_layout.setContentsMargins(0, 0, 0, 0)
        self.workspace_stack.addWidget(self.tables_container)

    def setup_left_sidebar(self):
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("SidebarFrame")
        self.sidebar_frame.setFixedWidth(80) 
        
        sidebar_layout = QVBoxLayout(self.sidebar_frame)
        sidebar_layout.setContentsMargins(5, 15, 5, 5)
        sidebar_layout.setSpacing(10)
        sidebar_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        sidebar_layout.addSpacing(5)

        # --- Przyciski Nawigacyjne ---
        self.btn_notes = QPushButton("📄")
        self.btn_notes.setCheckable(True)
        self.btn_notes.setChecked(True)
        self.btn_notes.setObjectName("BtnNotes")
        self.btn_notes.setToolTip("Notatki (📄)")
        self.btn_notes.clicked.connect(self.switch_to_notes_view)
        sidebar_layout.addWidget(self.btn_notes)
        
        self.btn_lists = QPushButton("📊")
        self.btn_lists.setCheckable(True)
        self.btn_lists.setObjectName("BtnLists")
        self.btn_lists.setToolTip("Listy (📊)")
        self.btn_lists.clicked.connect(self.switch_to_lists_view)
        sidebar_layout.addWidget(self.btn_lists)
        
        for btn in [self.btn_notes, self.btn_lists]:
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
            btn.setMinimumHeight(50)
        
        sidebar_layout.addStretch()

        self.setup_sidebar_logic()

    def setup_sidebar_logic(self):
        self.sidebar_button_group = QButtonGroup(self)
        self.sidebar_button_group.setExclusive(True)
        self.sidebar_button_group.addButton(self.btn_notes)
        self.sidebar_button_group.addButton(self.btn_lists)

    def switch_to_notes_view(self):
        self.workspace_stack.setCurrentIndex(0)
        self.tree_widget.setHeaderLabel("Notatkie")
        self.tree_search_input.clear()  # Czyści szukanie przy zmianie kategorii
        self.filter_tree_by_category("notes")
        self.total_price_label.setVisible(False)
        has_item = self.current_item is not None
        self.toggle_editor_tools(has_item, is_note=True)

    def switch_to_lists_view(self):
        self.workspace_stack.setCurrentIndex(1)
        self.tree_widget.setHeaderLabel("Listy")
        self.tree_search_input.clear()  # Czyści szukanie przy zmianie kategorii
        self.filter_tree_by_category("lists")
        self.total_price_label.setVisible(False)
        has_item = self.current_item is not None
        self.toggle_editor_tools(has_item, is_note=False)

    # ==========================================
    # MOTYWY I UX
    # ==========================================

    def apply_theme(self):
        app = QApplication.instance()
        app.setStyleSheet(themes.DARK_THEME if self.is_dark_mode else themes.LIGHT_THEME)

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()

    def show_toast(self, title, message, success=True):
        self.toast = ToastNotification(self, title, message, success)
        self.toast.show()

    def update_stats(self):
        if not self.text_editor.isEnabled():
            self.stats_label.setText(" Gotowy | Znaki: 0 | Słowa: 0 ")
            return
        text = self.text_editor.toPlainText()
        self.stats_label.setText(f" Znaki: {len(text)} | Słowa: {len(text.split())} ")

    def setup_table_controls(self):
        layout = QHBoxLayout()
        self.btn_add_row = QPushButton("+ Dodaj pozycję")
        self.btn_remove_row = QPushButton("- Usuń zaznaczone")
        layout.addWidget(self.btn_add_row); layout.addWidget(self.btn_remove_row); layout.addStretch()
        self.tables_layout.addLayout(layout)
        self.btn_add_row.clicked.connect(self.add_empty_row_to_active_table)
        self.btn_remove_row.clicked.connect(self.remove_selected_rows)

    # ==========================================
    # ZAPIS / ODCZYT / EKSPORT (Wersja MVC)
    # ==========================================

    def save_notebook(self):
        if self.is_loading: return
        
        # --- FIX 1: Zabezpieczenie przed nakładaniem się zapisów ---
        # Jeśli nie zamykamy programu, a w tle nadal trwa wysyłanie danych, 
        # odkładamy nowy zapis o 1 sekundę
        if not getattr(self, 'is_closing', False) and self.model.save_worker and self.model.save_worker.isRunning():
            self.save_timer.start(1000)
            return

        # --- NAPRAWA BŁĘDU Z ZAPISEM TABEL ---
        # Wymuszamy zapisanie tego, co jest aktualnie na ekranie (w tabeli/edytorze)
        # do pamięci wybranego elementu drzewka przed jego serializacją.
        self.auto_save_to_item()
        
        # Pobieramy dane z interfejsu (drzewka)
        data = NotebookHelper.serialize_tree(self.tree_widget, self.USER_ROLE_CONTENT, self.USER_ROLE_ICON, self.USER_ROLE_TYPE, self.USER_ROLE_DESIGN)
        
        # Aktualizujemy UI
        self.cloud_status.setText("☁️ Zapisywanie...")
        self.cloud_status.setStyleSheet("color: orange; margin-right: 15px; font-weight: bold;")
        
        # Zlecamy Modelowi wysłanie POST do API
        self.model.save_data(data)

    def on_save_finished(self, success, message):
        if getattr(self, 'is_closing', False): return
        if success:
            self.cloud_status.setText(f"☁️ {message}")
            self.cloud_status.setStyleSheet("color: #4CAF50; margin-right: 15px; font-weight: bold;")
            QTimer.singleShot(3000, lambda: self.cloud_status.setText(""))
            # USUNIĘTO: self.show_toast("Sukces", "Zsynchronizowano z chmurą.", True)
        else:
            self.cloud_status.setText(f"☁️ {message}")
            self.cloud_status.setStyleSheet("color: red; margin-right: 15px; font-weight: bold;")
            self.show_toast("Błąd", f"Nie udało się zapisać: {message}", False)

    def load_notebook(self):
        self.is_loading = True
        self.cloud_status.setText("☁️ Pobieranie danych...")
        self.cloud_status.setStyleSheet("color: #2196F3; margin-right: 15px; font-weight: bold;")
        # Zlecamy Modelowi
        self.model.load_data()

    def on_load_finished(self, success, data, message):
        if data:
            self.tree_widget.clear()
            NotebookHelper.deserialize_tree(data, self.tree_widget, self.USER_ROLE_CONTENT, self.USER_ROLE_ICON, self.USER_ROLE_TYPE, self.USER_ROLE_DESIGN)
        
        # Przywracamy filtr po wczytaniu danych
        if self.btn_notes.isChecked():
            self.filter_tree_by_category("notes")
        elif self.btn_lists.isChecked():
            self.filter_tree_by_category("lists")

        self.is_loading = False
        if success:
            self.cloud_status.setText("☁️ Gotowy")
            self.cloud_status.setStyleSheet("color: #4CAF50; margin-right: 15px; font-weight: bold;")
            QTimer.singleShot(3000, lambda: self.cloud_status.setText(""))
            # USUNIĘTO: self.show_toast("Wczytano", "Baza danych gotowa.", True)
        else:
            self.cloud_status.setText(f"☁️ {message}")
            self.cloud_status.setStyleSheet("color: red; margin-right: 15px; font-weight: bold;")
            self.show_toast("Błąd Ładowania", message, False)

    def export_to_pdf(self):
        if not self.current_item:
            self.show_toast("Błąd", "Wybierz najpierw notatkę lub listę.", False); return
        fp, _ = QFileDialog.getSaveFileName(self, "Eksportuj PDF", f"{self.current_item.text(0)}.pdf", "PDF (*.pdf)")
        if not fp: return
        printer = QPrinter(QPrinter.PrinterMode.HighResolution); printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat); printer.setOutputFileName(fp)
        it = self.current_item.data(0, self.USER_ROLE_TYPE) or "Note"
        if it == "Note": self.text_editor.document().print(printer)
        else:
            from PyQt6.QtWidgets import QTableWidget
            table = self.tables_container.findChild(QTableWidget)
            if not table: return
            data = self.extract_data_from_table(table)
            html = f"<h1>{self.current_item.text(0)}</h1><table border='1' width='100%'>"
            html += "<tr>" + "".join(f"<th>{table.horizontalHeaderItem(c).text()}</th>" for c in range(table.columnCount())) + "</tr>"
            for row in data:
                html += "<tr>" + "".join(f"<td>{'☑ Tak' if c is True else '☐ Nie' if c is False else c}</td>" for c in row) + "</tr>"
            html += "</table>"
            doc = QTextDocument(); doc.setHtml(html); doc.print(printer)
        self.show_toast("Sukces", "PDF gotowy!", True)

    # ==========================================
    # USTAWIENIA I ZAMYKANIE (Wersja MVC)
    # ==========================================

    def save_settings(self):
        conf = {"w": self.width(), "h": self.height(), "x": self.pos().x(), "y": self.pos().y(), "split": self.splitter.sizes(), "dark_mode": self.is_dark_mode}
        self.model.save_settings(conf)

    def load_settings(self):
        c = self.model.load_settings()
        if c:
            self.resize(c.get("w", 800), c.get("h", 600))
            self.move(c.get("x", 100), c.get("y", 100))
            self.splitter.setSizes(c.get("split", [200, 600]))
            self.is_dark_mode = c.get("dark_mode", False)
        else:
            g = QApplication.primaryScreen().geometry(); self.resize(int(g.width()*0.6), int(g.height()*0.6)); self.splitter.setSizes([200, 600])

    def closeEvent(self, event):
        self.is_closing = True
        self.save_settings(); self.save_notebook()
        if self.model.save_worker and self.model.save_worker.isRunning():
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor); self.model.save_worker.wait(); QApplication.restoreOverrideCursor()
        if self.search_dialog: self.search_dialog.close()
        event.accept()
