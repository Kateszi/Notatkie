# plik: dialog_search.py — Okno dialogowe Znajdź i Zamień
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QWidget, QCheckBox, QGridLayout)
from PyQt6.QtGui import QTextCursor, QTextDocument

class SearchDialog(QDialog):
    """Okno dialogowe Znajdź i Zamień z dedykowanym paskiem tytułu."""

    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.editor = editor
        self.match_indices = []
        self.current_match_idx = -1
        
        self.setWindowTitle("Znajdź i zamień")
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Styl główny
        self.setStyleSheet("""
            QDialog { background-color: transparent; }
            #MainContainer { 
                background-color: #1a1a1a; 
                border: 1px solid #333; 
                border-radius: 12px; 
            }
            #TitleBar { 
                background-color: #2b2b2b; 
                border-top-left-radius: 11px; 
                border-top-right-radius: 11px; 
            }
            QLabel { color: #ffffff; font-size: 11pt; }
            QLineEdit { 
                background-color: #252525; color: white; border: 1px solid #404040; 
                border-radius: 6px; padding: 10px; font-size: 11pt; min-width: 260px;
            }
            QLineEdit:focus { border: 2px solid #0078d4; background-color: #2a2a2a; }
            QPushButton { 
                background-color: #333333; color: white; border: none; 
                border-radius: 6px; padding: 10px 20px; font-size: 10pt; font-weight: bold;
            }
            QPushButton:hover { background-color: #444; }
            QPushButton#PrimaryBtn { background-color: #0078d4; }
            QPushButton#PrimaryBtn:hover { background-color: #1086e5; }
            QCheckBox { color: #ccc; spacing: 8px; font-size: 10pt; }
        """)

        # Główny układ
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        
        self.container = QWidget()
        self.container.setObjectName("MainContainer")
        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)
        
        # --- PASEK TYTUŁU (Taki jak na górze) ---
        self.title_bar = QWidget()
        self.title_bar.setObjectName("TitleBar")
        self.title_bar.setFixedHeight(35)
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(15, 0, 0, 0)
        title_layout.setSpacing(10)
        
        title_icon = QLabel("🔍")
        title_icon.setStyleSheet("font-size: 12pt; background: transparent;")
        title_text = QLabel("Znajdź i zamień")
        title_text.setStyleSheet("font-size: 10pt; color: #ddd; background: transparent;")
        
        # Krzyżyk w stylu systemowym
        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(45, 35)
        self.close_btn.setStyleSheet("""
            QPushButton { 
                background-color: transparent; 
                color: white; 
                border: none; 
                font-size: 14px; 
                border-top-right-radius: 11px;
                padding: 0;
            }
            QPushButton:hover { background-color: #e81123; }
        """)
        self.close_btn.clicked.connect(self.close)
        
        title_layout.addWidget(title_icon)
        title_layout.addWidget(title_text)
        title_layout.addStretch()
        title_layout.addWidget(self.close_btn)
        
        container_layout.addWidget(self.title_bar)
        
        # --- ZAWARTOŚĆ ---
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(20, 15, 20, 20)
        content_layout.setSpacing(15)
        
        grid = QGridLayout()
        grid.setSpacing(12)
        grid.addWidget(QLabel("Szukaj:"), 0, 0)
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Wpisz tekst...")
        grid.addWidget(self.find_input, 0, 1)

        grid.addWidget(QLabel("Zamień:"), 1, 0)
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Wpisz nowy tekst...")
        grid.addWidget(self.replace_input, 1, 1)
        content_layout.addLayout(grid)

        info_layout = QHBoxLayout()
        self.case_checkbox = QCheckBox("Wielkość liter")
        info_layout.addWidget(self.case_checkbox)
        info_layout.addStretch()
        self.counter_label = QLabel("0 / 0")
        self.counter_label.setStyleSheet("color: #0078d4; font-weight: bold; font-family: 'Consolas'; font-size: 11pt;")
        info_layout.addWidget(self.counter_label)
        content_layout.addLayout(info_layout)

        nav_row = QHBoxLayout()
        self.prev_btn = QPushButton("← Poprzednie")
        self.next_btn = QPushButton("Następne →")
        self.next_btn.setObjectName("PrimaryBtn")
        nav_row.addWidget(self.prev_btn)
        nav_row.addWidget(self.next_btn)
        content_layout.addLayout(nav_row)

        replace_row = QHBoxLayout()
        self.replace_btn = QPushButton("Zamień")
        self.replace_all_btn = QPushButton("Zamień wszystko")
        replace_row.addWidget(self.replace_btn)
        replace_row.addWidget(self.replace_all_btn)
        content_layout.addLayout(replace_row)
        
        container_layout.addWidget(content_widget)
        outer_layout.addWidget(self.container)

        # Sygnały
        self.find_input.textChanged.connect(self.update_matches)
        self.case_checkbox.stateChanged.connect(self.update_matches)
        self.next_btn.clicked.connect(self.find_next)
        self.prev_btn.clicked.connect(self.find_prev)
        self.replace_btn.clicked.connect(self.replace_text)
        self.replace_all_btn.clicked.connect(self.replace_all)
        self.find_input.returnPressed.connect(self.find_next)

    def update_matches(self):
        text = self.find_input.text()
        self.match_indices = []
        self.current_match_idx = -1
        if not text:
            self.counter_label.setText("0 / 0")
            return
        doc = self.editor.document()
        flags = QTextDocument.FindFlag(0)
        if self.case_checkbox.isChecked():
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        cursor = QTextCursor(doc)
        while True:
            cursor = doc.find(text, cursor, flags)
            if cursor.isNull(): break
            self.match_indices.append(cursor.selectionStart())
        total = len(self.match_indices)
        if total > 0:
            current_pos = self.editor.textCursor().selectionStart()
            for i, pos in enumerate(self.match_indices):
                if pos >= current_pos:
                    self.current_match_idx = i
                    break
            if self.current_match_idx == -1: self.current_match_idx = 0
            self.counter_label.setText(f"{self.current_match_idx + 1} / {total}")
        else:
            self.counter_label.setText("0 / 0")

    def find_next(self):
        if not self.match_indices: return
        self.current_match_idx = (self.current_match_idx + 1) % len(self.match_indices)
        self._goto_match()

    def find_prev(self):
        if not self.match_indices: return
        self.current_match_idx = (self.current_match_idx - 1) % len(self.match_indices)
        self._goto_match()

    def _goto_match(self):
        if 0 <= self.current_match_idx < len(self.match_indices):
            pos = self.match_indices[self.current_match_idx]
            text = self.find_input.text()
            cursor = self.editor.textCursor()
            cursor.setPosition(pos)
            cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor, len(text))
            self.editor.setTextCursor(cursor)
            self.editor.setFocus()
            self.counter_label.setText(f"{self.current_match_idx + 1} / {len(self.match_indices)}")

    def replace_text(self):
        text_to_find = self.find_input.text()
        replace_with = self.replace_input.text()
        if not text_to_find: return
        cursor = self.editor.textCursor()
        if cursor.hasSelection() and (
            (self.case_checkbox.isChecked() and cursor.selectedText() == text_to_find) or
            (not self.case_checkbox.isChecked() and cursor.selectedText().lower() == text_to_find.lower())
        ):
            cursor.insertText(replace_with)
            self.update_matches()
            self.find_next()
        else: self.find_next()

    def replace_all(self):
        text_to_find = self.find_input.text()
        replace_with = self.replace_input.text()
        if not text_to_find: return
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        doc = self.editor.document()
        flags = QTextDocument.FindFlag(0)
        if self.case_checkbox.isChecked(): flags |= QTextDocument.FindFlag.FindCaseSensitively
        search_cursor = QTextCursor(doc)
        count = 0
        while True:
            search_cursor = doc.find(text_to_find, search_cursor, flags)
            if search_cursor.isNull(): break
            search_cursor.insertText(replace_with)
            count += 1
        cursor.endEditBlock()
        self.update_matches()
        self.counter_label.setText(f"Zastąpiono: {count}")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
