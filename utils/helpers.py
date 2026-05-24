import json
import base64
import logging
from typing import Any, List, Dict, Tuple, Optional
from PyQt6.QtCore import Qt, QByteArray, QBuffer
from PyQt6.QtGui import QImage, QIcon, QPixmap
from PyQt6.QtWidgets import QTreeWidgetItem, QTreeWidget


class NotebookHelper:
    """Serializacja i deserializacja drzewka notatek do/z formatu JSON."""

    @staticmethod
    def serialize_tree(
        tree_widget: QTreeWidget,
        role_content: int,
        role_icon: int,
        role_type: int,
        role_design: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Konwertuje całe drzewo (QTreeWidget) na listę słowników.
        Używa list comprehensions dla krótszego zapisu.
        """
        return [
            NotebookHelper._serialize_node(
                tree_widget.topLevelItem(i),
                role_content, role_icon, role_type, role_design
            )
            for i in range(tree_widget.topLevelItemCount())
        ]

    @staticmethod
    def _serialize_node(
        item: QTreeWidgetItem,
        role_content: int,
        role_icon: int,
        role_type: int,
        role_design: Optional[int]
    ) -> Dict[str, Any]:
        """Prywatna funkcja rekurencyjna do serializacji pojedynczego węzła."""
        raw_content = item.data(0, role_content)
        content_str = json.dumps(raw_content, ensure_ascii=False) if isinstance(raw_content, list) else (str(raw_content) if raw_content else "")
        item_type = str(item.data(0, role_type)) if item.data(0, role_type) else "Note"

        node: Dict[str, Any] = {
            "name": item.text(0),
            "type": item_type,
            "content": content_str,
            "icon_base64": str(item.data(0, role_icon)) if item.data(0, role_icon) else "",
            "expanded": item.isExpanded(),
            "children": [
                NotebookHelper._serialize_node(item.child(i), role_content, role_icon, role_type, role_design)
                for i in range(item.childCount())
            ]
        }
        
        if role_design is not None:
            node["design"] = item.data(0, role_design)

        return node

    @staticmethod
    def deserialize_tree(
        data_list: List[Dict[str, Any]],
        parent_widget: Any,
        role_content: int,
        role_icon: int,
        role_type: int,
        role_design: Optional[int] = None
    ) -> None:
        """
        Odtwarza strukturę QTreeWidget z listy słowników JSON.
        Poszczególne zadania zostały zdekomponowane dla poprawy czytelności.
        """
        for entry in data_list:
            item = NotebookHelper._create_tree_item(parent_widget, entry, role_content, role_type, role_design)
            NotebookHelper._load_icon_from_base64(item, entry.get("icon_base64"), role_icon)
            
            children_data = entry.get("children")
            if children_data:
                NotebookHelper.deserialize_tree(
                    children_data, item, role_content, role_icon, role_type, role_design
                )

    @staticmethod
    def _create_tree_item(parent, entry: Dict[str, Any], role_content: int, role_type: int, role_design: Optional[int]) -> QTreeWidgetItem:
        """Prywatna funkcja ładująca podstawowe dane do obiektu QTreeWidgetItem."""
        item = QTreeWidgetItem(parent, [entry["name"]])
        item.setData(0, role_content, entry.get("content", ""))
        item.setData(0, role_type, entry.get("type", "Note"))
        item.setExpanded(entry.get("expanded", False))
        if role_design is not None and "design" in entry:
            item.setData(0, role_design, entry["design"])
        return item

    @staticmethod
    def _load_icon_from_base64(item: QTreeWidgetItem, icon_b64: Optional[str], role_icon: int) -> None:
        """Prywatna funkcja ustawiająca ikonę z Base64 (z wczesnym wyjściem w razie braku danych)."""
        if not icon_b64:
            return
            
        item.setData(0, role_icon, icon_b64)
        try:
            image_data = base64.b64decode(icon_b64)
            img = QImage.fromData(image_data)
            item.setIcon(0, QIcon(QPixmap.fromImage(img)))
        except Exception as img_err:
            logging.getLogger("Notatkie").error(f"Nie udało się wczytać ikony: {img_err}")


class ImageHelper:
    """Narzędzia wspomagające operacje na obrazkach, np. ich skalowanie i konwersję na Base64."""

    @staticmethod
    def convert_image_to_base64_and_icon(file_path: str) -> Tuple[str, QIcon]:
        """
        Wczytuje obraz, skaluje do 32x32px z zachowaniem proporcji
        i zwraca jako krotkę (base64_string, QIcon).
        """
        img = QImage(file_path)
        scaled_img = img.scaled(
            32, 32, 
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        byte_array = QByteArray()
        buffer = QBuffer(byte_array)
        buffer.open(QBuffer.OpenModeFlag.WriteOnly)
        scaled_img.save(buffer, "PNG")

        img_b64 = byte_array.toBase64().data().decode('utf-8')
        return img_b64, QIcon(QPixmap.fromImage(scaled_img))
