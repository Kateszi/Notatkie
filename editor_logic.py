# plik: editor_logic.py — Logika edycji tekstu, wyszukiwania i synchronizacji - Wersja MVC
from typing import Any, List, Dict
import json
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QTextCursor, QTextListFormat, QFont, QTextBlockFormat, QImage
from PyQt6.QtWidgets import QTableWidget, QColorDialog, QFileDialog, QMenu

class EditorTextLogic:
    """Mixin: Zaawansowana logika tekstowa — szukanie, formatowanie, statystyki."""

    def apply_bold(self) -> None:
        """Pogrubia zaznaczony tekst."""
        fmt = self.text_editor.currentCharFormat()
        fmt.setFontWeight(QFont.Weight.Bold if self.bold_action.isChecked() else QFont.Weight.Normal)
        self.text_editor.setCurrentCharFormat(fmt)

    def apply_italic(self) -> None:
        """Pochyla zaznaczony tekst (kursywa)."""
        fmt = self.text_editor.currentCharFormat()
        fmt.setFontItalic(self.italic_action.isChecked())
        self.text_editor.setCurrentCharFormat(fmt)

    def apply_underline(self) -> None:
        """Podkreśla zaznaczony tekst."""
        fmt = self.text_editor.currentCharFormat()
        fmt.setFontUnderline(self.underline_action.isChecked())
        self.text_editor.setCurrentCharFormat(fmt)

    def apply_strikethrough(self) -> None:
        """Przekreśla zaznaczony tekst."""
        fmt = self.text_editor.currentCharFormat()
        fmt.setFontStrikeOut(self.strike_action.isChecked())
        self.text_editor.setCurrentCharFormat(fmt)

    def apply_color(self) -> None:
        """Zmienia kolor zaznaczonego tekstu korzystając z systemowego dialogu palety barw."""
        color = QColorDialog.getColor(self.text_editor.textColor(), self)
        if color.isValid():
            self.text_editor.setTextColor(color)

    def change_heading(self, text: str) -> None:
        """Nakłada wybrany styl nagłówka (H1, H2) lub styl domyślny na aktywny blok tekstu."""
        cursor = self.text_editor.textCursor()
        cursor.beginEditBlock()
        fmt = cursor.charFormat()
        
        if text == "H1":
            fmt.setFontPointSize(20)
            fmt.setFontWeight(700)
        elif text == "H2":
            fmt.setFontPointSize(16)
            fmt.setFontWeight(700)
        else:
            fmt.setFontPointSize(12)
            fmt.setFontWeight(400)
            
        cursor.mergeCharFormat(fmt)
        cursor.endEditBlock()

    def clear_formatting(self) -> None:
        """Resetuje formatowanie całego zaznaczenia (lub dokumentu) do bezpiecznego standardu 12pt."""
        cursor = self.text_editor.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.Document)
        
        cursor.setCharFormat(self.text_editor.currentCharFormat())
        cursor.setBlockFormat(QTextBlockFormat())
        
        fmt = cursor.charFormat()
        fmt.setFontPointSize(12)
        fmt.setFontWeight(400)
        fmt.setFontItalic(False)
        fmt.setFontUnderline(False)
        fmt.setFontStrikeOut(False)
        cursor.setCharFormat(fmt)

    def align_left(self) -> None: 
        """Wyrównuje tekst do lewej."""
        self.text_editor.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
    def align_center(self) -> None: 
        """Wyśrodkowuje tekst."""
        self.text_editor.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
    def align_right(self) -> None: 
        """Wyrównuje tekst do prawej."""
        self.text_editor.setAlignment(Qt.AlignmentFlag.AlignRight)
        
    def align_justify(self) -> None: 
        """Justuje tekst do obu krawędzi."""
        self.text_editor.setAlignment(Qt.AlignmentFlag.AlignJustify)

    def insert_bullet_list(self) -> None:
        """Wstawia lub usuwa formatowanie wypunktowanej listy na danym bloku."""
        cursor = self.text_editor.textCursor()
        current_list = cursor.currentList()
        
        if current_list and current_list.format().style() == QTextListFormat.Style.ListDisc:
            cursor.beginEditBlock()
            cursor.setBlockFormat(QTextBlockFormat())
            cursor.endEditBlock()
        else:
            fmt = QTextListFormat()
            fmt.setStyle(QTextListFormat.Style.ListDisc)
            fmt.setIndent(1)
            cursor.createList(fmt)

    def insert_numbered_list(self) -> None:
        """Wstawia lub usuwa formatowanie numerowanej listy na danym bloku."""
        cursor = self.text_editor.textCursor()
        current_list = cursor.currentList()
        
        if current_list and current_list.format().style() == QTextListFormat.Style.ListDecimal:
            cursor.beginEditBlock()
            cursor.setBlockFormat(QTextBlockFormat())
            cursor.endEditBlock()
        else:
            fmt = QTextListFormat()
            fmt.setStyle(QTextListFormat.Style.ListDecimal)
            fmt.setIndent(1)
            fmt.setNumberSuffix(". ")
            cursor.createList(fmt)

    def transform_text_case(self) -> None:
        """Iteracyjnie zmienia wielkość liter: WSZYSTKIE, wszystkie, Z Pierwszej."""
        cursor = self.text_editor.textCursor()
        if not cursor.hasSelection(): 
            return
            
        txt = cursor.selectedText()
        if txt == txt.upper():
            res = txt.lower()
        elif txt == txt.lower():
            res = txt.capitalize()
        else:
            res = txt.upper()
            
        cursor.insertText(res)

    def set_strikethrough_selected_tasks(self, checked: bool) -> None:
        """Przekreśla (lub odkreśla) wybrane zadania w widoku listy/tabeli, wspierając również Kanban."""
        if self.workspace_stack.currentIndex() != 1:
            return

        for i in range(self.tables_layout.count()):
            widget = self.tables_layout.itemAt(i).widget()
            
            if isinstance(widget, QTableWidget):
                for item in widget.selectedItems():
                    font = item.font()
                    font.setStrikeOut(checked)
                    item.setFont(font)
                    
            elif type(widget).__name__ == "KanbanBoard":
                for kanban_list in [widget.todo_list, widget.progress_list, widget.done_list]:
                    for item in kanban_list.selectedItems():
                         font = item.font()
                         font.setStrikeOut(checked)
                         item.setFont(font)
                self.start_save_timer()
                break

    def open_search_dialog(self) -> None:
        """Uruchamia dialog wyszukiwania w notatce i zmusza do podświetlenia bieżącego węzła."""
        from dialogs import SearchDialog
        
        if not getattr(self, 'current_item', None):
            self.current_item = self.tree_widget.currentItem()
            if self.current_item:
                self.on_item_changed(self.current_item, None)

        if not getattr(self, 'current_item', None):
            self.show_toast("Info", "Najpierw wybierz notatkę z listy.", success=True)
            return

        item_type = self.current_item.data(0, self.USER_ROLE_TYPE) or "Note"
        if item_type != "Note":
            self.show_toast("Info", "Wyszukiwanie wewnątrz list nie jest jeszcze dostępne.", success=True)
            return

        if not getattr(self, 'search_dialog', None):
            self.search_dialog = SearchDialog(self.text_editor, self)
            
        self.search_dialog.show()
        self.search_dialog.raise_()
        self.search_dialog.activateWindow()
        self.search_dialog.find_input.setFocus()

    def insert_image_from_dialog(self) -> None:
        """Pobiera ścieżkę z dysku i wywołuje akcję wgrywania lokalnego zdjęcia do edytora HTML."""
        if not getattr(self, 'current_item', None) or self.workspace_stack.currentIndex() != 0: 
            return 
        
        path, _ = QFileDialog.getOpenFileName(
            self, "Wybierz obrazek", "", "Obrazy (*.png *.jpg *.jpeg *.gif *.bmp *.webp)"
        )
        if path:
            image = QImage(path)
            if not image.isNull():
                self.text_editor.upload_and_insert_image(image)

    def on_item_changed(self, current, previous) -> None:
        """Zarządza globalnym stanem aplikacji podczas przełączania węzłów na pasku nawigacji."""
        if getattr(self, 'is_loading', False): 
            return
            
        self.is_switching_items = True
        
        if previous: 
            self.save_current_item_data(previous)
            
        self.current_item = current
        self.update_breadcrumbs(current)
        
        if not current: 
            self._handle_empty_item_selection()
            return
            
        item_type = current.data(0, self.USER_ROLE_TYPE) or "Note"
        if item_type == "Note":
            self._handle_note_item_selection(current)
        else: 
            self._handle_table_item_selection(current, item_type)
            
        self.update_stats()
        QTimer.singleShot(100, self._reset_switching_flag)

    def _handle_empty_item_selection(self) -> None:
        """Wycisza narzędzia i blokuje przestrzeń roboczą dla braku selekcji."""
        self.text_editor.setEnabled(False)
        self.text_editor.clear()
        self.workspace_stack.setCurrentIndex(0)
        self.total_price_label.setVisible(False)
        self.toggle_editor_tools(False, is_note=True)

    def _handle_note_item_selection(self, current) -> None:
        """Wyświetla przestrzeń z edytorem tekstowym HTML dla wybranej notatki."""
        self.workspace_stack.setCurrentIndex(0)
        self.text_editor.setEnabled(True)
        self.text_editor.blockSignals(True)
        self.text_editor.setHtml(current.data(0, self.USER_ROLE_CONTENT) or "")
        self.text_editor.blockSignals(False)
        self.total_price_label.setVisible(False)
        self.toggle_editor_tools(True, is_note=True)

    def _handle_table_item_selection(self, current, item_type: str) -> None:
        """Wyświetla stosowny moduł tabelaryczny bądź Kanban w zależności od typu węzła."""
        self.workspace_stack.setCurrentIndex(1)
        self.render_table_view(current, item_type)
        self.toggle_editor_tools(True, is_note=False)

    def _reset_switching_flag(self) -> None:
        self.is_switching_items = False

    def save_current_item_data(self, item) -> None:
        """Przechwytuje bieżącą reprezentację z okna (tabelaryczną/tekstową) i zabezpiecza ją w drzewie (`item.setData`)."""
        item_type = item.data(0, self.USER_ROLE_TYPE) or "Note"
        old_content = item.data(0, self.USER_ROLE_CONTENT)
        
        if item_type == "Note":
            new_content = self.text_editor.toHtml()
            if old_content != new_content:
                item.setData(0, self.USER_ROLE_CONTENT, new_content)
        else:
            self._extract_and_save_workspace_data(item, old_content)

    def _extract_and_save_workspace_data(self, item, old_content: str) -> None:
        """Przechwytuje układ przestrzeni widgetowej podczas pracy nad zbiorami list / Kanbanem."""
        for i in range(self.tables_layout.count()):
            widget = self.tables_layout.itemAt(i).widget()
            
            if isinstance(widget, QTableWidget):
                new_content = self.extract_data_from_table(widget)
                if old_content != new_content:
                    item.setData(0, self.USER_ROLE_CONTENT, new_content)
                break
                
            elif type(widget).__name__ == "KanbanBoard":
                new_content = json.dumps(self._extract_kanban_data(widget))
                if old_content != new_content:
                    item.setData(0, self.USER_ROLE_CONTENT, new_content)
                break

    def _extract_kanban_data(self, board) -> List[Dict[str, Any]]:
        """Zrzuca wszystkie tickety z tablicy do prostej listy obiektów na cele Serializacji."""
        kanban_data = []
        lists_config = [
            (board.todo_list, "todo"), 
            (board.progress_list, "progress"), 
            (board.done_list, "done")
        ]
        
        for k_list, status in lists_config:
            for j in range(k_list.count()):
                list_item = k_list.item(j)
                bg = list_item.background()
                kanban_data.append({
                    "text": list_item.text(),
                    "status": status,
                    "color": bg.color().name() if bg.style() != Qt.BrushStyle.NoBrush else "",
                    "bold": list_item.font().bold()
                })
        return kanban_data

    def auto_save_to_item(self) -> None:
        """Automatyczne odpalanie wymuszonego cyklu pobrania danych z UI do pamięci."""
        if getattr(self, 'current_item', None): 
            self.save_current_item_data(self.current_item)

    def start_save_timer(self, *args, **kwargs) -> None:
        """Opóźnia uderzenie auto-zapisywania chroniąc przed zalaniem żądaniami w trakcie pisania."""
        if not getattr(self, 'is_loading', False) and not getattr(self, 'is_switching_items', False): 
            self.save_timer.start(1500)

    def setup_context_menu(self) -> None:
        """Aktywuje własne zasady dla menu kontekstowego edytora."""
        self.text_editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.text_editor.customContextMenuRequested.connect(self.show_custom_context_menu)

    def image_cursor_for_context_menu(self, pos) -> QTextCursor:
        """Wyłuskuje obrazek, nad którym zawiesił się kursor uruchamiający menu kontekstowe."""
        if hasattr(self.text_editor, "_image_cursor_at"):
            cursor = self.text_editor._image_cursor_at(pos)
            if cursor is not None: 
                return cursor
                
        cursor = self.text_editor.textCursor()
        if cursor.hasSelection() and cursor.selectionEnd() - cursor.selectionStart() == 1:
            image_cursor = QTextCursor(self.text_editor.document())
            image_cursor.setPosition(cursor.selectionStart())
            image_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
            if image_cursor.charFormat().isImageFormat(): 
                return image_cursor
        return None

    def show_custom_context_menu(self, pos) -> None:
        """Rozbudowuje klasyczne menu prawokliku wprowadzając usuwanie konkretnych obrazków pod kursorem."""
        menu = self.text_editor.createStandardContextMenu()
        image_cursor = self.image_cursor_for_context_menu(pos)
        
        if image_cursor:
            menu.addSeparator()
            del_action = menu.addAction("🗑 Usuń obrazek")
            del_action.triggered.connect(lambda: self.delete_image_at_cursor(image_cursor))
            
        menu.exec(self.text_editor.viewport().mapToGlobal(pos))

    def delete_image_at_cursor(self, cursor: QTextCursor) -> None:
        """Fizycznie wymazuje grafikę z okna edytora na bazie przekazanego kursora textowego."""
        cursor.removeSelectedText()
        self.auto_save_to_item()
