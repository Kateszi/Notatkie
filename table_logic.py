# plik: table_logic.py — Logika obsługi tabel i Kanbanu
import json
from typing import Any, List, Dict
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QTableWidget, QTableWidgetItem, QHeaderView, 
                             QCheckBox, QHBoxLayout, QWidget, QInputDialog, QMenu)
from PyQt6.QtGui import QColor, QBrush, QAction
from PyQt6.QtWidgets import QListWidgetItem
from dialogs import KanbanBoard, DateDialog

class TableLogic:
    """Mixin: Obsługa tabel i tablicy Kanban."""

    def create_shopping_table(self) -> QTableWidget:
        """Tworzy widget tabeli zakupów z domyślnymi nagłówkami."""
        table = QTableWidget(0, 4) 
        table.setHorizontalHeaderLabels(["Tytuł", "Wydatek", "Termin", "Notatka"])
        
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40) 
        
        table.itemChanged.connect(self.start_save_timer)
        table.itemChanged.connect(lambda *args: self.calculate_shopping_total(table))
        table.cellDoubleClicked.connect(lambda r, c: self.open_date_picker(table, r, c))
        
        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos: self.show_table_context_menu(table, pos))
        return table

    def create_todo_table(self) -> QTableWidget:
        """Tworzy widget tabeli zadań z domyślnymi nagłówkami."""
        table = QTableWidget(0, 5)
        table.setHorizontalHeaderLabels(["Zadanie", "Termin OD", "Termin DO", "Status", "Notatka"])
        
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)
        
        table.itemChanged.connect(self.start_save_timer)
        table.cellDoubleClicked.connect(lambda r, c: self.open_date_picker(table, r, c))
        
        table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        table.customContextMenuRequested.connect(lambda pos: self.show_table_context_menu(table, pos))
        return table

    def calculate_shopping_total(self, table: QTableWidget) -> None:
        """Oblicza sumę wydatków w tabeli zakupów."""
        total = 0.0
        for r in range(table.rowCount()):
            item = table.item(r, 1)
            if item and item.text():
                clean_str = item.text().replace(',', '.').replace('zł', '').replace('pln', '').replace(' ', '').strip()
                try: 
                    total += float(clean_str)
                except ValueError: 
                    pass
                    
        self.total_price_label.setText(f"Suma: {total:.2f} zł")
        self.total_price_label.setStyleSheet("font-weight: bold; color: #4CAF50; margin-right: 20px;")

    def add_empty_row_to_active_table(self) -> None:
        """Dodaje nowy wiersz do aktywnej tabeli lub nowe zadanie do Kanban."""
        if not self.current_item:
            return
            
        for i in range(self.tables_layout.count()):
            widget = self.tables_layout.itemAt(i).widget()
            
            if isinstance(widget, QTableWidget):
                if self.current_item.data(0, self.USER_ROLE_TYPE) == "Lista Zadań": 
                    self.add_todo_row(widget)
                else: 
                    self.insert_table_row(widget, widget.rowCount())
                return
                
            elif type(widget).__name__ == "KanbanBoard":
                txt, ok = QInputDialog.getText(self, "Nowe", "Zadanie:")
                if ok and txt.strip(): 
                    widget.todo_list.addItem(txt.strip())
                    self.start_save_timer()
                return

    def edit_kanban_item(self, item: QListWidgetItem) -> None:
        """Otwiera okno dialogowe do edycji zadania Kanban."""
        if not self.current_item:
            return
            
        txt, ok = QInputDialog.getText(self, "Edytuj", "Zadanie:", text=item.text())
        if ok and txt.strip():
            item.setText(txt.strip())
            self.start_save_timer()

    def remove_selected_rows(self) -> None:
        """Usuwa zaznaczone wiersze ze struktury tabeli lub wybrane elementy Kanban."""
        if not self.current_item:
            return
            
        for i in range(self.tables_layout.count()):
            widget = self.tables_layout.itemAt(i).widget()
            
            if isinstance(widget, QTableWidget):
                rows_to_remove = sorted({idx.row() for idx in widget.selectedIndexes()}, reverse=True)
                for r in rows_to_remove:
                    widget.removeRow(r)
                self.start_save_timer()
                self.calculate_shopping_total(widget)
                return
                
            elif type(widget).__name__ == "KanbanBoard":
                for kanban_list in [widget.todo_list, widget.progress_list, widget.done_list]:
                    for item in kanban_list.selectedItems():
                        kanban_list.takeItem(kanban_list.row(item))
                self.start_save_timer()
                return

    def add_todo_row(self, table: QTableWidget, task: str = "", date_from: str = "", date_to: str = "", notes: str = "") -> None:
        """Wstawia i odpowiednio formatuje wiersz w tabeli To-Do."""
        r = table.rowCount()
        table.insertRow(r)
        
        i_task = QTableWidgetItem(task)
        i_from = QTableWidgetItem(date_from)
        i_from.setFlags(i_from.flags() & ~Qt.ItemFlag.ItemIsEditable)
        
        i_to = QTableWidgetItem(date_to)
        i_to.setFlags(i_to.flags() & ~Qt.ItemFlag.ItemIsEditable)
        
        i_notes = QTableWidgetItem(notes)

        table.setItem(r, 0, i_task)
        table.setItem(r, 1, i_from)
        table.setItem(r, 2, i_to)
        table.setItem(r, 4, i_notes)
        
        cb_w = QWidget()
        lay = QHBoxLayout(cb_w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        cb = QCheckBox()
        cb.stateChanged.connect(self.start_save_timer)
        lay.addWidget(cb)
        table.setCellWidget(r, 3, cb_w)

    def populate_kanban_from_data(self, board: KanbanBoard, data: Any) -> None:
        """Ładuje dane Kanban ze sformatowanego ciągu JSON lub listy list."""
        if not data:
            return
        if isinstance(data, str):
            data = json.loads(data)
            
        for entry in data:
            if isinstance(entry, list): 
                task, status = entry
                is_bold, color_hex = False, ""
            else: 
                task, status = entry.get("v", ""), entry.get("s", "todo")
                is_bold, color_hex = entry.get("b", False), entry.get("c", "")
            
            target_list = board.todo_list
            if status == "progress":
                target_list = board.progress_list
            elif status == "done":
                target_list = board.done_list
            
            item = QListWidgetItem(task)
            if is_bold:
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            if color_hex:
                item.setBackground(QBrush(QColor(color_hex)))
                
            target_list.addItem(item)

    def populate_table_from_data(self, table: QTableWidget, table_data: Any, list_type: str) -> None:
        """Odbudowuje zawartość QTableWidget z tablicy wielowymiarowej (JSON)."""
        if not table_data:
            return
        if isinstance(table_data, str):
            table_data = json.loads(table_data)
            
        table.setRowCount(0)
        table.blockSignals(True)
        
        for r_idx, r_data in enumerate(table_data):
            table.insertRow(r_idx)
            for c_idx, val in enumerate(r_data):
                if c_idx >= table.columnCount():
                    continue 
                
                if list_type == "Lista Zadań" and c_idx == 3:
                    self._create_checkbox_cell(table, r_idx, c_idx, bool(val))
                else:
                    self._create_text_cell(table, r_idx, c_idx, val)
                    
        table.blockSignals(False)
        if list_type == "Lista Zakupów":
            self.calculate_shopping_total(table)

    def _create_checkbox_cell(self, table: QTableWidget, row: int, col: int, checked: bool) -> None:
        """Prywatna metoda pomocnicza osadzająca zcentrowany QCheckBox w tabeli."""
        cb_w = QWidget()
        lay = QHBoxLayout(cb_w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        cb = QCheckBox()
        cb.setChecked(checked)
        cb.stateChanged.connect(self.start_save_timer)
        lay.addWidget(cb)
        table.setCellWidget(row, col, cb_w)

    def _create_text_cell(self, table: QTableWidget, row: int, col: int, val: Any) -> None:
        """Prywatna metoda ładująca tekst i opcjonalnie style (kolor, grubość)."""
        text_val = val["v"] if isinstance(val, dict) else str(val)
        item = QTableWidgetItem(text_val)
        
        if isinstance(val, dict):
            if val.get("b"):
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            if val.get("c"):
                item.setBackground(QBrush(QColor(val["c"])))

        header = table.horizontalHeaderItem(col)
        if header and "Termin" in header.text():
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            
        table.setItem(row, col, item)

    def extract_data_from_table(self, table: QTableWidget) -> List[List[Any]]:
        """Zwraca zawartość tabeli jako listę list (wiersze x kolumny)."""
        return [self._extract_row_data(table, r) for r in range(table.rowCount())]

    def _extract_row_data(self, table: QTableWidget, row: int) -> List[Any]:
        """Prywatna metoda zbierająca dane dla zadanego wiersza z tabeli."""
        row_data = []
        for c in range(table.columnCount()):
            widget = table.cellWidget(row, c)
            if widget and widget.layout() and widget.layout().count() > 0:
                cb = widget.layout().itemAt(0).widget()
                if type(cb).__name__ == "QCheckBox":
                    row_data.append(cb.isChecked())
                    continue

            item = table.item(row, c)
            if item:
                bg = item.background()
                c_hex = bg.color().name() if bg.style() != Qt.BrushStyle.NoBrush else ""
                is_bold = item.font().bold()
                
                if is_bold or c_hex:
                    row_data.append({"v": item.text(), "b": is_bold, "c": c_hex})
                else:
                    row_data.append(item.text())
            else:
                row_data.append("")
        return row_data

    def render_table_view(self, item: Any, item_type: str) -> None:
        """Przebudowuje i ładuje kontener zawierający specyficzną dla notatki listę."""
        self._clear_tables_layout()
        self.setup_table_controls()
        
        if item_type == "Lista Zakupów":
            table = self.create_shopping_table()
            self.total_price_label.setVisible(True)
        elif item_type == "Lista Zadań":
            table = self.create_todo_table()
            self.total_price_label.setVisible(False)
        elif item_type == "Tablica Kanban":
            table = KanbanBoard()
            self.total_price_label.setVisible(False)
            self._connect_kanban_signals(table)
        else: 
            table = QTableWidget(0, 1)
            table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            table.setHorizontalHeaderLabels(["Treść"])
            table.verticalHeader().setDefaultSectionSize(40) 
            self.total_price_label.setVisible(False)
            table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            table.customContextMenuRequested.connect(lambda pos: self.show_table_context_menu(table, pos))
            
        self.tables_layout.addWidget(table)
        
        raw_data = item.data(0, self.USER_ROLE_CONTENT)
        if raw_data:
            if item_type == "Tablica Kanban":
                self.populate_kanban_from_data(table, raw_data)
            else: 
                self.populate_table_from_data(table, raw_data, item_type)

    def _clear_tables_layout(self) -> None:
        """Prywatna metoda czyszcząca istniejące widgety w panelu tabel."""
        for i in reversed(range(self.tables_layout.count())):
            item = self.tables_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                for j in reversed(range(item.layout().count())):
                    w = item.layout().itemAt(j).widget()
                    if w: w.deleteLater()
                self.tables_layout.removeItem(item)

    def _connect_kanban_signals(self, board: KanbanBoard) -> None:
        """Prywatna metoda spinająca akcje QListWidget KanbanBoard'a."""
        board.todo_list.model().rowsInserted.connect(self.start_save_timer)
        board.progress_list.model().rowsInserted.connect(self.start_save_timer)
        board.done_list.model().rowsInserted.connect(self.start_save_timer)
        
        board.todo_list.itemDoubleClicked.connect(self.edit_kanban_item)
        board.progress_list.itemDoubleClicked.connect(self.edit_kanban_item)
        board.done_list.itemDoubleClicked.connect(self.edit_kanban_item)
        
        for kanban_list in [board.todo_list, board.progress_list, board.done_list]:
            kanban_list.customContextMenuRequested.connect(
                lambda pos, l=kanban_list: self.show_kanban_context_menu(l, pos)
            )

    def open_date_picker(self, table: QTableWidget, row: int, col: int) -> None:
        """Otwiera selektor daty dla odpowiednich kolumn (np. zawierających 'Termin')."""
        header = table.horizontalHeaderItem(col)
        if header and "Termin" in header.text():
            dialog = DateDialog(self)
            if dialog.exec():
                item = table.item(row, col)
                if item:
                    item.setText(dialog.get_date_string())
                self.start_save_timer()

    def show_table_context_menu(self, table: QTableWidget, pos) -> None:
        """Konstruuje listę akcji kontekstowych dostępnych na tabeli dla bieżącego zaznaczenia."""
        menu = QMenu(self)
        index = table.indexAt(pos)
        
        if index.isValid():
            clear_action = QAction("Wyczyść pole", self)
            clear_action.triggered.connect(lambda: self.clear_table_cell(table, index))
            menu.addAction(clear_action)
            menu.addSeparator()
            
            delete_row_action = QAction("Usuń wiersz", self)
            delete_row_action.triggered.connect(lambda: self.delete_table_row(table, index.row()))
            menu.addAction(delete_row_action)
            menu.addSeparator()
            
            add_above_action = QAction("Dodaj wiersz powyżej", self)
            add_above_action.triggered.connect(lambda: self.insert_table_row(table, index.row()))
            menu.addAction(add_above_action)

            add_below_action = QAction("Dodaj wiersz poniżej", self)
            add_below_action.triggered.connect(lambda: self.insert_table_row(table, index.row() + 1))
            menu.addAction(add_below_action)
        else:
            add_row_action = QAction("Dodaj wiersz", self)
            add_row_action.triggered.connect(lambda: self.add_empty_row_to_active_table())
            menu.addAction(add_row_action)

        menu.exec(table.viewport().mapToGlobal(pos))

    def clear_table_cell(self, table: QTableWidget, index) -> None:
        """Czyszczenie zawartości wskazanego pola (tekstu i/lub checkboxa)."""
        item = table.item(index.row(), index.column())
        if item:
            item.setText("")
        
        widget = table.cellWidget(index.row(), index.column())
        if widget:
            cb = widget.findChild(QCheckBox)
            if cb:
                cb.setChecked(False)
            
        self.start_save_timer()

    def delete_table_row(self, table: QTableWidget, row: int) -> None:
        """Usuwa konkretny wiersz z widżetu i wymusza aktualizację."""
        table.removeRow(row)
        self.start_save_timer()
        self.calculate_shopping_total(table)

    def insert_table_row(self, table: QTableWidget, row: int) -> None:
        """Wstawia nowy pusty wiersz w konkretnym indeksie (zachowując restrykcje dla komórek terminów)."""
        table.insertRow(row)
        for c in range(table.columnCount()):
            item = QTableWidgetItem("")
            header = table.horizontalHeaderItem(c)
            if header and "Termin" in header.text():
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            table.setItem(row, c, item)
        self.start_save_timer()

    def show_kanban_context_menu(self, list_widget, pos) -> None:
        """Odpowiada za zaserwowanie okna z podręcznymi akcjami dla Kanbana (kolory, grubość trzcionki)."""
        menu = QMenu(self)
        item = list_widget.itemAt(pos)
        
        if item:
            edit_act = QAction("Edytuj", self)
            edit_act.triggered.connect(lambda: self.edit_kanban_item(item))
            menu.addAction(edit_act)
            
            bold_act = QAction("Pogrubienie", self)
            bold_act.setCheckable(True)
            bold_act.setChecked(item.font().bold())
            bold_act.triggered.connect(lambda: self.toggle_kanban_item_bold(item))
            menu.addAction(bold_act)
            
            color_act = QAction("Kolor tła...", self)
            color_act.triggered.connect(lambda: self.set_kanban_item_color(item))
            menu.addAction(color_act)
            
            menu.addSeparator()
            
            del_act = QAction("Usuń", self)
            del_act.triggered.connect(lambda: self.delete_kanban_item(list_widget, item))
            menu.addAction(del_act)
            menu.addSeparator()

            add_above_act = QAction("Dodaj powyżej", self)
            add_above_act.triggered.connect(lambda: self.insert_kanban_item(list_widget, list_widget.row(item)))
            menu.addAction(add_above_act)

            add_below_act = QAction("Dodaj poniżej", self)
            add_below_act.triggered.connect(lambda: self.insert_kanban_item(list_widget, list_widget.row(item) + 1))
            menu.addAction(add_below_act)
        else:
            add_act = QAction("Dodaj zadanie", self)
            add_act.triggered.connect(self.add_empty_row_to_active_table)
            menu.addAction(add_act)
            
        menu.exec(list_widget.viewport().mapToGlobal(pos))

    def delete_kanban_item(self, list_widget, item) -> None:
        """Zdejmuje zadanie z wybranej listy w KanbanBoard."""
        list_widget.takeItem(list_widget.row(item))
        self.start_save_timer()

    def toggle_kanban_item_bold(self, item) -> None:
        """Przełącza atrybut pogrubienia tekstu dla danego zadania w Kanban."""
        font = item.font()
        font.setBold(not font.bold())
        item.setFont(font)
        self.start_save_timer()

    def insert_kanban_item(self, list_widget, row: int) -> None:
        """Wstawia nowe pole zadania na tablicę w odpowiednim slocie."""
        txt, ok = QInputDialog.getText(self, "Nowe", "Zadanie:")
        if ok and txt.strip():
            list_widget.insertItem(row, txt.strip())
            self.start_save_timer()

    def set_kanban_item_color(self, item) -> None:
        """Przypina wybrany kolor z natywnej palety jako tło zadania. Dobiera kontrast dla napisu."""
        from PyQt6.QtWidgets import QColorDialog
        color = QColorDialog.getColor()
        if color.isValid():
            item.setBackground(QBrush(color))
            lum = 0.299 * color.red() + 0.587 * color.green() + 0.114 * color.blue()
            item.setForeground(QBrush(Qt.GlobalColor.white if lum < 128 else Qt.GlobalColor.black))
            self.start_save_timer()
