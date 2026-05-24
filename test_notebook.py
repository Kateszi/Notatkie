# plik: test_notebook.py — Testy jednostkowe (Standard Pytest)
import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QTreeWidget, QTreeWidgetItem
from helpers import NotebookHelper

# Definiujemy stałe ról danych (tak jak w main.py)
R_C = Qt.ItemDataRole.UserRole
R_I = Qt.ItemDataRole.UserRole + 1
R_T = Qt.ItemDataRole.UserRole + 2

# W pytest nazwy funkcji testowych muszą zaczynać się od "test_"
# Argument "qtbot" to magiczne narzędzie z pytest-qt, które symuluje aplikację okienkową

def test_serializacja_pustego_drzewka(qtbot):
    """Testuje czy puste drzewko zwraca pustą listę."""
    tree = QTreeWidget()
    qtbot.addWidget(tree) # Dodajemy widget do środowiska testowego
    
    data = NotebookHelper.serialize_tree(tree, R_C, R_I, R_T)
    
    # Zamiast try..except i sygnałów, używamy "assert"
    assert data == [], "Puste drzewko powinno zwrócić pustą listę"

def test_serializacja_jednego_elementu(qtbot):
    """Testuje serializację jednej notatki z danymi."""
    tree = QTreeWidget()
    qtbot.addWidget(tree)
    
    item = QTreeWidgetItem(tree, ["Testowa Notatka"])
    item.setData(0, R_C, "<b>Treść</b>")
    item.setData(0, R_I, "ikona_base64")
    item.setData(0, R_T, "Note")
    
    data = NotebookHelper.serialize_tree(tree, R_C, R_I, R_T)
    
    # Sprawdzamy czy zgadzają się wszystkie parametry
    assert len(data) == 1
    assert data[0]["name"] == "Testowa Notatka"
    assert data[0]["content"] == "<b>Treść</b>"
    assert data[0]["type"] == "Note"

def test_deserializacja_zagniezdzona(qtbot):
    """Testuje czy poprawnie odtwarzana jest struktura folderów i notatek."""
    json_data = [{
        "name": "Folder_1", 
        "type": "Folder", 
        "content": "", 
        "expanded": True, 
        "children": [
            {"name": "Notatka_Wewnetrzna", "type": "Note", "content": "Tajna treść"}
        ]
    }]
    
    tree = QTreeWidget()
    qtbot.addWidget(tree)
    
    # Odtwarzamy drzewko
    NotebookHelper.deserialize_tree(json_data, tree, R_C, R_I, R_T)
    
    # Sprawdzamy czy folder główny się zgadza
    root_item = tree.topLevelItem(0)
    assert root_item.text(0) == "Folder_1"
    
    # Sprawdzamy dziecko
    child_item = root_item.child(0)
    assert child_item.text(0) == "Notatka_Wewnetrzna"
    assert child_item.data(0, R_C) == "Tajna treść"
