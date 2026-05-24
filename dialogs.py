# plik: dialogs.py — Okna dialogowe aplikacji (Search, Toast, Kanban, Date)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QPoint, QDate
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QLabel, QWidget, QListWidget, QAbstractItemView,
                             QRadioButton, QCalendarWidget, QDateEdit, QCheckBox, QGridLayout)
from PyQt6.QtGui import QTextCursor, QTextDocument, QColor

from dialog_search import SearchDialog

class ToastNotification(QWidget):
    """Pływające powiadomienie z animacją wjazdu/zjazdu (styl mobilny)."""

    def __init__(self, parent, title, message, success=True, duration=3000):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        container = QWidget(self)
        if success:
            container.setStyleSheet("background-color: #2E7D32; color: white; border-radius: 8px; padding: 10px;")
        else:
            container.setStyleSheet("background-color: #C62828; color: white; border-radius: 8px; padding: 10px;")

        cont_layout = QVBoxLayout(container)
        cont_layout.addWidget(QLabel(f"<b>{title}</b>"))
        cont_layout.addWidget(QLabel(message))
        layout.addWidget(container)

        self.adjustSize()

        parent_rect = parent.rect()
        target_pos = parent.mapToGlobal(
            QPoint(parent_rect.width() - self.width() - 20, parent_rect.height() - self.height() - 40))
        start_pos = QPoint(target_pos.x(), target_pos.y() + 50)
        self.move(start_pos)

        self.animation = QPropertyAnimation(self, b"pos")
        self.animation.setDuration(300)
        self.animation.setStartValue(start_pos)
        self.animation.setEndValue(target_pos)
        self.animation.start()

        QTimer.singleShot(duration, self.fade_out)

    def fade_out(self):
        self.animation = QPropertyAnimation(self, b"pos")
        self.animation.setDuration(300)
        self.animation.setStartValue(self.pos())
        self.animation.setEndValue(QPoint(self.pos().x(), self.pos().y() + 50))
        self.animation.finished.connect(self.close)
        self.animation.start()


class KanbanList(QListWidget):
    """Pojedyncza kolumna na tablicy Kanban z obsługą Drag & Drop."""
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.title = title
        
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        
        self.setStyleSheet("""
            QListWidget { background-color: transparent; border: none; outline: none; }
            QListWidget::item { 
                background-color: palette(base); color: palette(text); 
                padding: 12px; margin: 5px; border-radius: 6px; 
                border: 1px solid palette(mid); font-weight: bold;
                font-size: 13pt;
            }
            QListWidget::item:hover { border: 1px solid palette(highlight); }
            QListWidget::item:selected { background-color: palette(highlight); color: palette(highlightedText); }
        """)

class KanbanBoard(QWidget):
    """Główna tablica trzymająca 3 kolumny Kanban."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.todo_list = KanbanList("Do zrobienia")
        self.progress_list = KanbanList("W trakcie")
        self.done_list = KanbanList("Gotowe")

        self.done_list.setStyleSheet(self.done_list.styleSheet() + "QListWidget::item { text-decoration: line-through; color: gray; }")

        columns = [("📌 Do zrobienia", self.todo_list), 
                   ("⏳ W trakcie", self.progress_list), 
                   ("✅ Gotowe", self.done_list)]

        for title, k_list in columns:
            col_widget = QWidget()
            col_layout = QVBoxLayout(col_widget)
            col_layout.setContentsMargins(10, 10, 10, 10)
            
            col_widget.setStyleSheet("background-color: rgba(128, 128, 128, 0.1); border-radius: 10px; margin: 5px;")
            
            lbl = QLabel(f"<b>{title}</b>")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("background-color: transparent; border: none; font-size: 16px; padding: 5px;")
            
            col_layout.addWidget(lbl)
            col_layout.addWidget(k_list)
            self.layout.addWidget(col_widget)

class DateDialog(QDialog):
    """Okienko wyboru pojedynczej daty lub zakresu za pomocą kalendarza."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wybierz termin")
        self.setModal(True)
        layout = QVBoxLayout(self)

        self.radio_single = QRadioButton("Jeden dzień")
        self.radio_range = QRadioButton("Zakres dat")
        self.radio_single.setChecked(True)

        r_layout = QHBoxLayout()
        r_layout.addWidget(self.radio_single)
        r_layout.addWidget(self.radio_range)
        layout.addLayout(r_layout)

        self.cal_single = QCalendarWidget()
        layout.addWidget(self.cal_single)

        self.range_widget = QWidget()
        range_layout = QHBoxLayout(self.range_widget)
        
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate())
        
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        
        self.date_to.setMinimumDate(self.date_from.date())
        self.date_from.dateChanged.connect(self.date_to.setMinimumDate)
        
        range_layout.addWidget(QLabel("Od:"))
        range_layout.addWidget(self.date_from)
        range_layout.addWidget(QLabel("Do:"))
        range_layout.addWidget(self.date_to)
        layout.addWidget(self.range_widget)
        
        self.range_widget.setVisible(False)
        self.radio_single.toggled.connect(self.toggle_view)

        btn_layout = QHBoxLayout()
        btn_ok = QPushButton("Gotowe")
        btn_cancel = QPushButton("Anuluj")
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_ok)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def toggle_view(self):
        is_single = self.radio_single.isChecked()
        self.cal_single.setVisible(is_single)
        self.range_widget.setVisible(not is_single)
        self.adjustSize()

    def get_date_string(self):
        if self.radio_single.isChecked():
            return self.cal_single.selectedDate().toString("dd.MM.yyyy")
        else:
            df = self.date_from.date().toString("dd.MM.yyyy")
            dt = self.date_to.date().toString("dd.MM.yyyy")
            return f"{df} - {dt}"
