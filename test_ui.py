# plik: test_ui.py — Testy komponentów interfejsu (Poprawione v4)
import pytest
from PyQt6.QtCore import QPoint, Qt, QUrl
from PyQt6.QtGui import QImage, QTextCursor, QTextDocument, QTextImageFormat
from PyQt6.QtWidgets import QWidget, QTextEdit
from dialogs import ToastNotification, SearchDialog
from editor_logic import EditorTextLogic
from widgets import PremiumEditor

def test_toast_notification(qtbot):
    """Sprawdza czy Toast się tworzy i pokazuje."""
    parent = QWidget()
    # Dodajemy tylko rodzica do qtbot
    qtbot.addWidget(parent)
    parent.show()
    
    # Nie dodajemy toasta do qtbot.addWidget, bo jest on dzieckiem parent
    toast = ToastNotification(parent, "T", "M", success=True, duration=999999)
    toast.show()
    
    assert toast.isVisible()

def test_search_dialog_logic(qtbot):
    """Sprawdza czy SearchDialog poprawnie przekazuje tekst do wyszukiwania."""
    editor = QTextEdit()
    editor.setPlainText("Ala ma kota")
    qtbot.addWidget(editor)
    
    dialog = SearchDialog(editor)
    # SearchDialog nie ma rodzica w Twoim kodzie (parent=None domyślnie),
    # więc tu musimy użyć addWidget
    qtbot.addWidget(dialog)
    dialog.show()
    
    dialog.find_input.setText("kota")
    qtbot.mouseClick(dialog.next_btn, Qt.MouseButton.LeftButton)
    
    assert editor.textCursor().selectedText() == "kota"

def test_premium_editor_init(qtbot):
    """Sprawdza inicjalizację edytora."""
    editor = PremiumEditor()
    qtbot.addWidget(editor)
    assert editor.acceptDrops() is True

def test_premium_editor_single_click_selects_image(qtbot):
    """Sprawdza czy pojedynczy klik zaznacza obrazek jako jeden obiekt."""
    editor = PremiumEditor()
    editor.resize(300, 120)
    qtbot.addWidget(editor)

    image = QImage(20, 20, QImage.Format.Format_RGB32)
    image.fill(0xff0000)
    editor.document().addResource(
        QTextDocument.ResourceType.ImageResource,
        QUrl("test-image"),
        image)

    cursor = editor.textCursor()
    cursor.insertText("abc ")
    image_position = cursor.position()
    cursor.insertImage("test-image")
    cursor.insertText(" def")

    editor.show()
    cursor.setPosition(image_position)
    image_rect = editor.cursorRect(cursor)

    qtbot.mouseClick(
        editor.viewport(),
        Qt.MouseButton.LeftButton,
        pos=image_rect.topLeft() + QPoint(10, 10))

    assert editor.textCursor().selectedText() == "\ufffc"

def test_context_menu_detects_clicked_image(qtbot):
    """Sprawdza czy logika menu kontekstowego rozpoznaje obrazek pod kursorem."""
    editor = PremiumEditor()
    editor.resize(300, 120)
    qtbot.addWidget(editor)

    image = QImage(20, 20, QImage.Format.Format_RGB32)
    image.fill(0xff0000)
    editor.document().addResource(
        QTextDocument.ResourceType.ImageResource,
        QUrl("test-image"),
        image)

    cursor = editor.textCursor()
    cursor.insertText("abc ")
    image_position = cursor.position()
    cursor.insertImage("test-image")
    cursor.insertText(" def")

    editor.show()
    cursor.setPosition(image_position)
    image_rect = editor.cursorRect(cursor)

    logic = type("DummyEditorLogic", (EditorTextLogic,), {})()
    logic.text_editor = editor
    image_cursor = logic.image_cursor_for_context_menu(
        image_rect.topLeft() + QPoint(10, 10))

    assert image_cursor is not None
    assert image_cursor.charFormat().isImageFormat()

def test_themes_availability():
    """Sprawdza czy pliki motywów są kompletne."""
    import themes
    assert hasattr(themes, "DARK_THEME")
    assert hasattr(themes, "LIGHT_THEME")
