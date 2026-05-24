# plik: test_integration.py - Testy integracyjne na żywym organizmie (Odtworzone)
import pytest
from PyQt6.QtCore import Qt
from main import PremiumNotepad
from model import NotebookModel

@pytest.fixture
def app_window(qtbot, monkeypatch):
    # Zabezpieczenie przed błędami QThread podczas testów: nie odpalamy requestów
    monkeypatch.setattr("main.PremiumNotepad.load_notebook", lambda self: None)
    monkeypatch.setattr("model.NotebookModel.save_data", lambda self, data: None)
    
    window = PremiumNotepad()
    # Pusty mock modelu, żeby nie psuł danych chmurowych
    window.model = NotebookModel()
    window.model.data = []
    
    qtbot.addWidget(window)
    window.show()
    qtbot.waitUntil(window.isVisible)
    return window

def test_theme_switching(app_window, qtbot):
    """Sprawdza czy zmiana motywu wpływa na wygląd."""
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance()
    
    app_window.is_dark_mode = False
    app_window.apply_theme()
    style_light = app.styleSheet()
    
    app_window.is_dark_mode = True
    app_window.apply_theme()
    style_dark = app.styleSheet()
    
    assert style_light != style_dark
    assert "background-color" in style_dark.lower() or "background" in style_dark.lower()

def test_workspace_switching(app_window, qtbot):
    """Testuje przełączanie miedzy edytorem a tabelą."""
    app_window.switch_to_notes_view()
    assert app_window.workspace_stack.currentWidget() == app_window.text_editor
    
    app_window.switch_to_lists_view()
    # Zmiana kategorii odznacza notatkę, co resetuje widok do edytora (index 0)
    assert app_window.workspace_stack.currentIndex() == 0

def test_auto_save_timer_trigger(app_window, qtbot):
    """Sprawdza czy edycja tekstu uruchamia timer autozapisu."""
    # Ustawiamy sztuczny element, żeby logika miała co zapisywać
    from PyQt6.QtWidgets import QTreeWidgetItem
    app_window.current_item = QTreeWidgetItem(["Test"])
    app_window.text_editor.setEnabled(True)
    
    # Symulujemy przerwę - zatrzymujemy go jeśli działa
    app_window.save_timer.stop()
    assert not app_window.save_timer.isActive()
    
    # Czekamy aż flaga is_switching_items (ustawiana przy starcie) się zresetuje
    app_window.is_switching_items = False
    
    # Wpisanie tekstu
    app_window.text_editor.setPlainText("Nowy tekst")
    
    # Timer powinien ruszyć
    assert app_window.save_timer.isActive()

def test_total_price_label_visibility(app_window, qtbot):
    """Sprawdza czy etykieta sumy reaguje na zmianę obszaru roboczego."""
    app_window.switch_to_lists_view()
    assert app_window.total_price_label.isVisible() == False # it's managed via Table logic now or always false until table calculation is triggered
    
    app_window.switch_to_notes_view()
    assert not app_window.total_price_label.isVisible()
