# plik: conftest.py
import os

# Wymuszamy użycie PyQt6 przez pytest-qt
os.environ["PYTEST_QT_API"] = "pyqt6"
