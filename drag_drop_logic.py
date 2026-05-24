# plik: drag_drop_logic.py — przeciąganie treści edytora do drzewka notatek

from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtGui import QTextCursor, QTextDocument


TREE_ITEM_MIME = "application/x-qabstractitemmodeldatalist"
START_FRAGMENT = "<!--StartFragment-->"
END_FRAGMENT = "<!--EndFragment-->"


class NoteDragDropLogic:
    """Mixin: obsługa zrzucania treści edytora na notatki w drzewku."""

    def handle_tree_viewport_drag_drop(self, event):
        if event.type() == QEvent.Type.DragEnter:
            return self._handle_note_drag_enter(event)
        if event.type() == QEvent.Type.DragMove:
            return self._handle_note_drag_move(event)
        if event.type() == QEvent.Type.Drop:
            return self._handle_note_drop(event)
        return False

    def _is_note_content_drag(self, mime_data):
        return (
            mime_data.hasHtml()
            and not mime_data.hasFormat(TREE_ITEM_MIME)
        )

    def _event_source_is_text_editor(self, event):
        try:
            source = event.source()
        except AttributeError:
            return False

        return source in (self.text_editor, self.text_editor.viewport())

    def _note_item_at_event(self, event):
        item = self.tree_widget.itemAt(event.position().toPoint())
        if item and item.data(0, self.USER_ROLE_TYPE) == "Note":
            return item
        return None

    def _accept_note_drop(self, event):
        if self._event_source_is_text_editor(event):
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.acceptProposedAction()

    def _handle_note_drag_enter(self, event):
        if not self._is_note_content_drag(event.mimeData()):
            return False

        self._accept_note_drop(event)
        return True

    def _handle_note_drag_move(self, event):
        if not self._is_note_content_drag(event.mimeData()):
            return False

        item = self._note_item_at_event(event)
        if item and not self._is_same_open_note_drag(event, item):
            self._accept_note_drop(event)
        else:
            event.ignore()
        return True

    def _handle_note_drop(self, event):
        if not self._is_note_content_drag(event.mimeData()):
            return False

        item = self._note_item_at_event(event)
        if not item or self._is_same_open_note_drag(event, item):
            event.ignore()
            return True

        fragment_html = self._html_fragment_from_mime(event.mimeData())
        updated_html = self._append_html_to_note(item, fragment_html)

        self._accept_note_drop(event)
        self._refresh_editor_after_note_drop(item, updated_html)
        self.start_save_timer()
        return True

    def _is_same_open_note_drag(self, event, item):
        return item == self.current_item and self._event_source_is_text_editor(event)

    def _html_fragment_from_mime(self, mime_data):
        html = mime_data.html()
        start = html.find(START_FRAGMENT)
        end = html.find(END_FRAGMENT)

        if start != -1 and end != -1 and start < end:
            start += len(START_FRAGMENT)
            return html[start:end]

        return html

    def _append_html_to_note(self, item, fragment_html):
        current_content = item.data(0, self.USER_ROLE_CONTENT) or ""

        doc = QTextDocument()
        doc.setHtml(current_content)

        cursor = QTextCursor(doc)
        cursor.movePosition(QTextCursor.MoveOperation.End)
        if not doc.isEmpty():
            cursor.insertBlock()
        cursor.insertHtml(fragment_html)

        updated_html = doc.toHtml()
        item.setData(0, self.USER_ROLE_CONTENT, updated_html)
        return updated_html

    def _refresh_editor_after_note_drop(self, item, updated_html):
        if self.current_item != item:
            return

        self.text_editor.blockSignals(True)
        self.text_editor.setHtml(updated_html)
        self.text_editor.blockSignals(False)
