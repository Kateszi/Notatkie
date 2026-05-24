from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QComboBox, QLineEdit, QPushButton, QDialogButtonBox
from PyQt6.QtCore import Qt

class ParagraphDialog(QDialog):
    def __init__(self, current_top=0, current_bottom=0, current_line_height=100, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Akapit")
        layout = QVBoxLayout(self)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Odstęp przed (px):"))
        self.spin_top = QSpinBox()
        self.spin_top.setRange(0, 500)
        self.spin_top.setValue(int(current_top))
        row1.addWidget(self.spin_top)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Odstęp po (px):"))
        self.spin_bottom = QSpinBox()
        self.spin_bottom.setRange(0, 500)
        self.spin_bottom.setValue(int(current_bottom))
        row2.addWidget(self.spin_bottom)
        layout.addLayout(row2)

        row3 = QHBoxLayout()
        row3.addWidget(QLabel("Interlinia:"))
        self.combo_lh = QComboBox()
        self.combo_lh.addItems(["Pojedyncza (1.0)", "1.15", "1.5", "Podwójna (2.0)"])
        # Map current to combo
        if current_line_height >= 200: self.combo_lh.setCurrentIndex(3)
        elif current_line_height >= 150: self.combo_lh.setCurrentIndex(2)
        elif current_line_height >= 115: self.combo_lh.setCurrentIndex(1)
        else: self.combo_lh.setCurrentIndex(0)
        row3.addWidget(self.combo_lh)
        layout.addLayout(row3)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_values(self):
        lh_map = {0: 100, 1: 115, 2: 150, 3: 200}
        return self.spin_top.value(), self.spin_bottom.value(), lh_map[self.combo_lh.currentIndex()]

class TableDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wstaw Tabelę")
        layout = QVBoxLayout(self)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Liczba kolumn:"))
        self.spin_cols = QSpinBox()
        self.spin_cols.setRange(1, 20)
        self.spin_cols.setValue(3)
        row1.addWidget(self.spin_cols)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Liczba wierszy:"))
        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(1, 100)
        self.spin_rows.setValue(3)
        row2.addWidget(self.spin_rows)
        layout.addLayout(row2)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_values(self):
        return self.spin_rows.value(), self.spin_cols.value()

class HyperlinkDialog(QDialog):
    def __init__(self, selected_text="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wstaw Hiperłącze")
        layout = QVBoxLayout(self)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Tekst do wyświetlenia:"))
        self.edit_text = QLineEdit(selected_text)
        row1.addWidget(self.edit_text)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Adres (URL):"))
        self.edit_url = QLineEdit("http://")
        row2.addWidget(self.edit_url)
        layout.addLayout(row2)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_values(self):
        return self.edit_text.text(), self.edit_url.text()

class ChartDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Wstaw Wykres")
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Wprowadź wartości oddzielone przecinkiem (np. 10, 25, 14, 30):"))
        self.edit_values = QLineEdit("10, 20, 30, 40")
        layout.addWidget(self.edit_values)

        layout.addWidget(QLabel("Tytuł wykresu:"))
        self.edit_title = QLineEdit("Mój Wykres")
        layout.addWidget(self.edit_title)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_values(self):
        vals = [int(v.strip()) for v in self.edit_values.text().split(',') if v.strip().isdigit()]
        return vals, self.edit_title.text()

