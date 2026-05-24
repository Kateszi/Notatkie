from PyQt6.QtCore import QMimeData, Qt
from PyQt6.QtWidgets import QTreeWidgetItem

from drag_drop_logic import NoteDragDropLogic


class DummyDragDropLogic(NoteDragDropLogic):
    USER_ROLE_CONTENT = Qt.ItemDataRole.UserRole


def test_html_fragment_from_mime_uses_start_end_fragment():
    mime_data = QMimeData()
    mime_data.setHtml(
        '<html><body>before<!--StartFragment--><img src="x" />'
        '<!--EndFragment-->after</body></html>'
    )

    logic = DummyDragDropLogic()

    assert logic._html_fragment_from_mime(mime_data) == '<img src="x" />'


def test_append_html_to_note_does_not_insert_full_document_wrapper():
    item = QTreeWidgetItem(["Target"])
    logic = DummyDragDropLogic()

    updated_html = logic._append_html_to_note(item, '<img src="x" />')

    assert '<img src="x" />' in updated_html
    assert 'StartFragment' not in updated_html
    assert item.data(0, logic.USER_ROLE_CONTENT) == updated_html
