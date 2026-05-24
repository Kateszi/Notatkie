# plik: tree_logic.py — Logika drzewka i nawigacji
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTreeWidgetItem, QInputDialog, QFileDialog, QMessageBox
from utils.helpers import ImageHelper

class TreeLogic:
    """Mixin: Zarządzanie strukturą drzewka, filtrowaniem i nawigacją."""

    def _is_item_visible_by_category(self, item_type: str, category: str) -> bool:
        """Ocenia, czy dany typ elementu pasuje do zadanej kategorii głównej ('notes', 'lists', 'all')."""
        list_types = {"Lista Ogólna", "Lista Zakupów", "Lista Zadań", "Tablica Kanban"}
        if category == "notes":
            return item_type not in list_types
        if category == "lists":
            return item_type in list_types or item_type is None
        return True

    def filter_tree_by_category(self, category: str) -> None:
        """
        Filtruje drzewko wyświetlając jedynie wybraną kategorię elementów.
        Automatycznie czyści obecną selekcję.
        """
        def _iterate_items(parent: QTreeWidgetItem) -> None:
            for i in range(parent.childCount()):
                item = parent.child(i)
                is_visible = self._is_item_visible_by_category(item.data(0, self.USER_ROLE_TYPE), category)
                item.setHidden(not is_visible)
                _iterate_items(item)
                
        self.tree_widget.clearSelection()
        self.tree_widget.setCurrentItem(None)
        self.on_item_changed(None, None)
        _iterate_items(self.tree_widget.invisibleRootItem())

    def filter_tree(self, text: str) -> None:
        """
        Przeszukuje drzewko wg frazy podanej w `text`, z jednoczesnym uwzględnieniem
        aktualnie aktywnej kategorii na pasku bocznym (notatki/listy).
        Rozwija gałęzie, w których znaleziono dopasowania.
        """
        search_query = text.lower()
        current_cat = "notes" if self.btn_notes.isChecked() else ("lists" if self.btn_lists.isChecked() else "all")

        def _search_node(item: QTreeWidgetItem) -> bool:
            cat_match = self._is_item_visible_by_category(item.data(0, self.USER_ROLE_TYPE), current_cat)
            text_match = search_query in item.text(0).lower()
            
            # Ewaluujemy dzieci używając list comprehension (rekurencja)
            child_matches = [_search_node(item.child(i)) for i in range(item.childCount())]
            has_matching_child = any(child_matches)
            
            is_visible = (text_match and cat_match) or has_matching_child
            item.setHidden(not is_visible)
            
            if has_matching_child and search_query: 
                item.setExpanded(True)
            return is_visible

        self.tree_widget.setUpdatesEnabled(False)
        for i in range(self.tree_widget.topLevelItemCount()):
            _search_node(self.tree_widget.topLevelItem(i))
        self.tree_widget.setUpdatesEnabled(True)

    def update_breadcrumbs(self, item: QTreeWidgetItem) -> None:
        """Odświeża etykietę ze ścieżką (breadcrumbs) dla aktualnie wybranego elementu."""
        if not item:
            self.breadcrumbs_label.setText("Wybierz notatkę z drzewka...")
            return
            
        path = []
        current = item
        while current:
            path.insert(0, current.text(0))
            current = current.parent()
        self.breadcrumbs_label.setText(" > ".join(path))

    def handle_context_menu_action(self, act, item: QTreeWidgetItem, n_note, n_list, icon_action, ren, dele) -> None:
        """Rozwiązuje akcje z menu kontekstowego i deleguje do odpowiednich funkcji pomocniczych."""
        if not act: 
            return
            
        if act == n_note: 
            self.create_tree_item(item, "Note")
        elif act == n_list: 
            self.create_new_list_item(item)
        elif item and act == icon_action: 
            self.change_item_icon(item)
        elif item and act == ren: 
            self.rename_item(item)
        elif item and act == dele: 
            self.delete_item(item)

    def show_tree_context_menu(self, pos) -> None:
        """Wyświetla menu kontekstowe drzewka w oparciu o bieżący kontekst."""
        from PyQt6.QtWidgets import QMenu
        item = self.tree_widget.itemAt(pos)
        menu = QMenu()
        
        n_note = menu.addAction("📄 Nowa Notatka") if self.btn_notes.isChecked() else None
        n_list = menu.addAction("📊 Nowa Lista") if self.btn_lists.isChecked() else None
        menu.addSeparator()
        
        icon_action = menu.addAction("🖼️ Zmień ikonę") if item else None
        ren = menu.addAction("✏️ Zmień nazwę") if item else None
        dele = menu.addAction("🗑️ Usuń") if item else None
            
        act = menu.exec(self.tree_widget.viewport().mapToGlobal(pos))
        self.handle_context_menu_action(act, item, n_note, n_list, icon_action, ren, dele)

    def create_new_list_item(self, parent_item: QTreeWidgetItem = None) -> None:
        """Uruchamia dialog tworzenia nowej specjalizowanej listy."""
        list_types = ["Lista Ogólna", "Lista Zakupów", "Lista Zadań", "Tablica Kanban"]
        list_type, type_ok = QInputDialog.getItem(self, "Nowa Lista", "Wybierz typ listy:", list_types, 0, False)
        
        if not type_ok or not list_type:
            return
            
        name, name_ok = QInputDialog.getText(self, "Nazwa", f"Nazwa dla: {list_type}")
        if name_ok and name:
            it = QTreeWidgetItem(parent_item or self.tree_widget, [name])
            it.setData(0, self.USER_ROLE_TYPE, list_type)
            self.tree_widget.setCurrentItem(it)

    def create_tree_item(self, parent: QTreeWidgetItem, item_type: str = "Note") -> None:
        """Uruchamia dialog tworzenia nowego standardowego elementu (notatki)."""
        name, ok = QInputDialog.getText(self, "Nowy", "Nazwa:")
        if ok and name:
            it = QTreeWidgetItem(parent or self.tree_widget, [name])
            it.setData(0, self.USER_ROLE_TYPE, item_type)
            self.tree_widget.setCurrentItem(it)

    def change_item_icon(self, item: QTreeWidgetItem) -> None:
        """Pozwala wybrać i ustawić nową ikonę z pliku graficznego."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Wybierz obrazek", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            img_b64, icon = ImageHelper.convert_image_to_base64_and_icon(file_path)
            item.setData(0, self.USER_ROLE_ICON, img_b64)
            item.setIcon(0, icon)

    def rename_item(self, item: QTreeWidgetItem) -> None:
        """Pobiera nową nazwę od użytkownika i zmienia tytuł węzła."""
        name, ok = QInputDialog.getText(self, "Zmień", "Nazwa:", text=item.text(0))
        if ok and name: 
            item.setText(0, name)
            self.update_breadcrumbs(item)

    def delete_item(self, item: QTreeWidgetItem) -> None:
        """Pyta użytkownika o zgodę na usunięcie węzła i kasuje z drzewka."""
        if QMessageBox.question(self, "Usuń", "Na pewno?") == QMessageBox.StandardButton.Yes:
            parent = item.parent() or self.tree_widget.invisibleRootItem()
            parent.removeChild(item)
            self.on_item_changed(None, None)

    def zoom_tree(self, delta: int) -> None:
        """Skaluje czcionki i ikony w drzewku zgodnie z zadanym współczynnikiem przybliżenia/oddalenia."""
        from PyQt6.QtCore import QSize
        self.tree_font_size = max(8, min(40, getattr(self, 'tree_font_size', 11) + (delta * 2)))
        self.tree_icon_size = max(16, min(80, getattr(self, 'tree_icon_size', 20) + (delta * 4)))
        
        font = self.tree_widget.font()
        font.setPointSize(self.tree_font_size)
        self.tree_widget.setFont(font)
        
        header_font = self.tree_widget.header().font()
        header_font.setPointSize(self.tree_font_size)
        self.tree_widget.header().setFont(header_font)
        
        self.tree_widget.setIconSize(QSize(self.tree_icon_size, self.tree_icon_size))
        self.tree_widget.setIndentation(int(self.tree_font_size * 1.5))
        
        self.tree_widget.resizeColumnToContents(0)
        self.tree_widget.updateGeometries()
        self.tree_widget.viewport().update()
