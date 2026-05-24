# plik: ui_bars.py
from PyQt6.QtCore import QPoint
from PyQt6.QtWidgets import QFontComboBox, QComboBox, QToolButton
from PyQt6.QtGui import QAction, QFont

class UIBarsMixin:
    """Mixin odpowiedzialny za tworzenie menu i pasków narzędziowych."""
    def create_menu_bar(self):
        # Pasek systemowy został usunięty zgodnie z architekturą pojedynczej Wstążki.
        pass

    def create_ribbon(self):
        from ui_ribbon import RibbonWidget
        self.ribbon = RibbonWidget(self, None)

    def toggle_editor_tools(self, state, is_note=True):
        """Włącza/wyłącza Ribbon w zależności od kontekstu."""
        if hasattr(self, 'ribbon'):
            self.ribbon.setVisible(state and is_note)
            if state and is_note:
                self.ribbon.setCurrentIndex(1)  # Wymusza zakładkę "Narzędzia główne" po kliknięciu notatki
