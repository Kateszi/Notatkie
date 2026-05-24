# plik: test_unit.py - Testy jednostkowe logiki i pomocników (Odtworzone)
import pytest
import os
import base64
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QColor, QIcon
from helpers import ImageHelper

def test_image_helper_valid_image(qtbot, tmp_path):
    """Testuje czy ImageHelper poprawnie ładuje i skaluje obraz."""
    img_path = str(tmp_path / "test.png")
    img = QImage(100, 100, QImage.Format.Format_RGB32)
    img.fill(QColor("red"))
    img.save(img_path)

    b64, icon = ImageHelper.convert_image_to_base64_and_icon(img_path)
    
    assert isinstance(b64, str)
    assert len(b64) > 0
    assert isinstance(icon, QIcon)
    
    decoded = base64.b64decode(b64)
    assert len(decoded) > 0

def test_image_helper_invalid_image(qtbot, tmp_path):
    """Testuje ImageHelper z niepoprawnym plikiem graficznym."""
    img_path = str(tmp_path / "bad.png")
    with open(img_path, "w") as f:
        f.write("To nie jest obrazek")
        
    b64, icon = ImageHelper.convert_image_to_base64_and_icon(img_path)
    assert isinstance(b64, str)
    assert isinstance(icon, QIcon)

def test_image_helper_nonexistent_file(qtbot):
    """Testuje ImageHelper dla nieistniejącego pliku."""
    b64, icon = ImageHelper.convert_image_to_base64_and_icon("plik_widmo.png")
    assert isinstance(b64, str)
    assert isinstance(icon, QIcon)

def test_image_helper_base64_raw_format(qtbot, tmp_path):
    """Upewnia się, że ImageHelper zwraca 'czysty' format Base64 bez nagłówków URI."""
    img_path = str(tmp_path / "test2.png")
    img = QImage(10, 10, QImage.Format.Format_RGB32)
    img.fill(QColor("blue"))
    img.save(img_path)

    b64, icon = ImageHelper.convert_image_to_base64_and_icon(img_path)
    assert not b64.startswith("data:")
