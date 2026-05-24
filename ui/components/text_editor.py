# plik: widgets.py — PremiumEditor (edytor tekstu z obsługą obrazków)

from PyQt6.QtCore import Qt, QUrl, QByteArray, QBuffer, QIODevice, QPointF, QTimer, QRect, QMimeData
from PyQt6.QtWidgets import QApplication, QTextEdit, QMessageBox, QWidget
from PyQt6.QtGui import QImage, QFont, QTextCursor, QTextDocument, QTextImageFormat, QTextCharFormat, QPainter, QPen, QColor, QDrag, QTextDocumentFragment
import re
from image_overlay import ImageResizerOverlay
from PyQt6.QtWidgets import QHBoxLayout, QToolButton, QFontComboBox, QComboBox

class MiniToolbar(QWidget):
    def __init__(self, actions_handler, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.actions_handler = actions_handler
        
        # Główny kontener na zaokrąglone tło
        self.container = QWidget(self)
        self.container.setObjectName("MiniToolbarContainer")
        
        # Cień
        from PyQt6.QtWidgets import QGraphicsDropShadowEffect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 4)
        self.container.setGraphicsEffect(shadow)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15) # Miejsce na cień
        main_layout.addWidget(self.container)
        
        layout = QHBoxLayout(self.container)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)
        
        self.setStyleSheet("""
            QWidget#MiniToolbarContainer {
                background-color: rgba(30, 30, 35, 230);
                border: 1px solid rgba(255, 255, 255, 30);
                border-radius: 12px;
            }
            QToolButton {
                background-color: transparent;
                border: none;
                color: #E0E0E0;
                padding: 6px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: rgba(255, 255, 255, 20);
            }
            QToolButton:checked {
                background-color: rgba(60, 140, 255, 100);
                color: white;
            }
            QComboBox, QFontComboBox {
                background-color: rgba(20, 20, 24, 200);
                color: #E0E0E0;
                border: 1px solid rgba(255, 255, 255, 20);
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 12px;
            }
            QComboBox:hover, QFontComboBox:hover {
                border: 1px solid rgba(255, 255, 255, 60);
                background-color: rgba(30, 30, 35, 200);
            }
        """)
        
        self.font_box = QFontComboBox()
        self.font_box.setMinimumWidth(120)
        self.font_box.currentFontChanged.connect(lambda f: self.actions_handler.text_editor.setCurrentFont(f) if hasattr(self.actions_handler, "text_editor") else None)
        
        self.size_box = QComboBox()
        self.size_box.addItems([str(i) for i in range(8, 72, 2)])
        self.size_box.currentTextChanged.connect(lambda s: self.actions_handler.text_editor.setFontPointSize(float(s)) if hasattr(self.actions_handler, "text_editor") else None)
        
        self.btn_bold = QToolButton()
        self.btn_bold.setText("B")
        self.btn_bold.setCheckable(True)
        self.btn_bold.clicked.connect(self.actions_handler.apply_bold)
        font_b = self.btn_bold.font(); font_b.setBold(True); self.btn_bold.setFont(font_b)
        
        self.btn_italic = QToolButton()
        self.btn_italic.setText("I")
        self.btn_italic.setCheckable(True)
        self.btn_italic.clicked.connect(self.actions_handler.apply_italic)
        font_i = self.btn_italic.font(); font_i.setItalic(True); self.btn_italic.setFont(font_i)
        
        self.btn_under = QToolButton()
        self.btn_under.setText("U")
        self.btn_under.setCheckable(True)
        self.btn_under.clicked.connect(self.actions_handler.apply_underline)
        font_u = self.btn_under.font(); font_u.setUnderline(True); self.btn_under.setFont(font_u)
        
        self.btn_color = QToolButton()
        self.btn_color.setText("A🎨")
        self.btn_color.clicked.connect(self.actions_handler.apply_color)
        
        layout.addWidget(self.font_box)
        layout.addWidget(self.size_box)
        layout.addWidget(self.btn_bold)
        layout.addWidget(self.btn_italic)
        layout.addWidget(self.btn_under)
        layout.addWidget(self.btn_color)
        
    def update_format(self, fmt):
        font = fmt.font()
        self.font_box.blockSignals(True)
        self.font_box.setCurrentFont(font)
        self.font_box.blockSignals(False)
        
        self.size_box.blockSignals(True)
        point_size = int(font.pointSize())
        if point_size > 0:
            self.size_box.setCurrentText(str(point_size))
        self.size_box.blockSignals(False)
        
        self.btn_bold.setChecked(font.bold())
        self.btn_italic.setChecked(font.italic())
        self.btn_under.setChecked(font.underline())

class PremiumEditor(QTextEdit):
    """Zaawansowany edytor z obsługą Drag & Drop zdjęć (Base64)."""
    
    from PyQt6.QtCore import pyqtSignal
    zoom_changed = pyqtSignal(int)

    def wheelEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            delta = 1 if event.angleDelta().y() > 0 else -1
            self.zoom_changed.emit(delta)
            event.accept()
        else:
            super().wheelEvent(event)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        default_font = QFont("Segoe UI", 12)
        if default_font.pointSize() <= 0:
            default_font.setPointSize(12)
        self.setFont(default_font)
        self.document().setDefaultFont(default_font)
        self.setTabStopDistance(40.0) # Standardowe wcięcie dla list i tabulatora
        self._downloading_images = set()
        self._workers = []
        self.watermark_text = ""
        
        # A4 Print Layout Setup & Default Theme
        self.setStyleSheet("QTextEdit { background-color: #E0E0E0; border: none; color: #000000; }")
        self.viewport().setStyleSheet("background-color: white; border: 1px solid #999;")
        self.document().setDocumentMargin(40) # Wewnętrzny margines kartki A4
        self.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        
        # Integracja Overlay do manipulacji obrazkami
        self.resizer_overlay = ImageResizerOverlay(self)
        self.verticalScrollBar().valueChanged.connect(self.resizer_overlay.update_geometry)
        self.horizontalScrollBar().valueChanged.connect(self.resizer_overlay.update_geometry)
        self.textChanged.connect(self.resizer_overlay.update_geometry)
        
        # Integracja autokorekty (Spellchecker)
        from spellchecker_highlighter import SpellCheckerHighlighter
        self.highlighter = SpellCheckerHighlighter(self.document())

    def setHtml(self, html):
        self._downloading_images.clear() # Czyścimy cache pobierania przy nowej treści
        self.resizer_overlay.detach()
        super().setHtml(html)

    def clear(self):
        self._downloading_images.clear()
        self.resizer_overlay.detach()
        super().clear()

    def paintEvent(self, event):
        super().paintEvent(event)
        if hasattr(self, 'watermark_text') and self.watermark_text:
            painter = QPainter(self.viewport())
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(QColor(180, 180, 180, 80)) # Półprzezroczysty, jasnoszary
            font = QFont("Arial", 60, QFont.Weight.Bold)
            painter.setFont(font)
            painter.translate(self.viewport().width() / 2, self.viewport().height() / 2)
            painter.rotate(-45)
            rect = painter.fontMetrics().boundingRect(self.watermark_text)
            painter.drawText(-rect.width() // 2, rect.height() // 2, self.watermark_text)
            painter.end()

    def set_document_theme(self, theme_name):
        if theme_name == "Klasyczny":
            outer_bg, inner_bg, text_col = "#E0E0E0", "white", "#000000"
        elif theme_name == "Ciemny":
            outer_bg, inner_bg, text_col = "#111111", "#1e1e1e", "#d4d4d4"
        elif theme_name == "Sepia":
            outer_bg, inner_bg, text_col = "#d3c5b0", "#f4ecd8", "#5b4636"
        elif theme_name == "Hacker":
            outer_bg, inner_bg, text_col = "#000000", "#000000", "#00ff00"
        else:
            return

        self.setStyleSheet(f"QTextEdit {{ background-color: {outer_bg}; border: none; color: {text_col}; }}")
        self.viewport().setStyleSheet(f"background-color: {inner_bg}; border: 1px solid #999;")
        
        # Aktualizacja formatowania domyślnego dla nowo wpisywanego tekstu
        fmt = self.currentCharFormat()
        fmt.setForeground(QColor(text_col))
        self.setCurrentCharFormat(fmt)

    def _image_cursor_at(self, pos):
        """Pomocnicza metoda wykrywająca obrazek pod wskazanymi współrzędnymi viewportu."""
        cursor = self.cursorForPosition(pos)
        
        # Sprawdzamy czy kliknięcie jest w pionie w obrębie linii
        rect = self.cursorRect(cursor)
        if pos.y() < rect.top() or pos.y() > rect.bottom():
            return None

        # 1. Sprawdzamy znak bezpośrednio po prawej od kursora
        test_cursor = QTextCursor(cursor)
        test_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
        if test_cursor.charFormat().isImageFormat():
            # Zwracamy kursor umieszczony przed obrazkiem
            return test_cursor

        # 2. Sprawdzamy znak bezpośrednio po lewej
        if cursor.position() > 0:
            test_cursor = QTextCursor(cursor)
            test_cursor.movePosition(QTextCursor.MoveOperation.Left)
            test_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
            if test_cursor.charFormat().isImageFormat():
                # Przesuwamy kursor o 1 znak w lewo, aby stał przed obrazkiem
                cursor.movePosition(QTextCursor.MoveOperation.Left)
                test_cursor = QTextCursor(cursor)
                test_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
                return test_cursor

        return None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Stała ramka 20px ze wszystkich stron, edytor rozciąga się na całą szerokość
        self.setViewportMargins(20, 20, 20, 20)

    def mousePressEvent(self, event):
        # Jeśli kliknięto w edytor, ukrywamy nakładkę, chyba że kliknięto w obrazek
        if self.resizer_overlay.isVisible():
            self.resizer_overlay.detach()

        if (event.button() == Qt.MouseButton.LeftButton
                and event.modifiers() == Qt.KeyboardModifier.NoModifier):
            
            image_cursor = self._image_cursor_at(event.position().toPoint())
            if image_cursor is not None:
                # Blokujemy domyślną obsługę i wywołujemy nasz overlay
                cursor = QTextCursor(image_cursor)
                cursor.setPosition(image_cursor.selectionStart())
                self.setTextCursor(cursor)
                
                self.resizer_overlay.attach_to_image(image_cursor)
                event.accept()
                return

        if event.button() == Qt.MouseButton.RightButton:
            image_cursor = self._image_cursor_at(event.position().toPoint())
            if image_cursor is not None:
                self.setTextCursor(image_cursor)
                event.accept()
                return

        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        """Podwójne kliknięcie: izoluje tekst od obrazków."""
        if self.resizer_overlay.isVisible():
            self.resizer_overlay.detach()

        if event.button() == Qt.MouseButton.LeftButton:
            image_cursor = self._image_cursor_at(event.position().toPoint())
            if image_cursor is not None:
                self.setTextCursor(image_cursor)
                event.accept()
                return

            # Pobieramy precyzyjną pozycję kliknięcia ZANIM Qt ją przesunie
            click_cursor = self.cursorForPosition(event.position().toPoint())
            actual_click_pos = click_cursor.position()
            
            # Pobranie zaznaczenia "słowa" przez Qt (które może być błędne)
            cursor = QTextCursor(click_cursor)
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
            
            if '\ufffc' in cursor.selectedText():
                doc = self.document()
                # Szukamy granic słowa startując od faktycznego miejsca kliknięcia
                start_pos, end_pos = actual_click_pos, actual_click_pos
                
                while start_pos > 0 and doc.characterAt(start_pos-1) not in ('\ufffc', ' '):
                    start_pos -= 1
                while end_pos < doc.characterCount() and doc.characterAt(end_pos) not in ('\ufffc', ' '):
                    end_pos += 1
                    
                new_cursor = QTextCursor(doc)
                new_cursor.setPosition(start_pos)
                new_cursor.setPosition(end_pos, QTextCursor.MoveMode.KeepAnchor)
                self.setTextCursor(new_cursor)
            else:
                self.setTextCursor(cursor)
            
            event.accept()
            return

        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        """Obsługa klawiszy, usuwanie aktywnego obrazka."""
        if self.resizer_overlay.isVisible():
            if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
                if self.resizer_overlay.image_cursor:
                    self.resizer_overlay.image_cursor.removeSelectedText()
                self.resizer_overlay.detach()
                event.accept()
                return
            else:
                self.resizer_overlay.detach()

        cursor = self.textCursor()
        lst = cursor.currentList()
        
        if lst:
            # Enter na pustym polu -> zakończ listę
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and cursor.block().text().strip() == "":
                cursor.beginEditBlock()
                fmt = cursor.blockFormat()
                fmt.setObjectIndex(-1)
                cursor.setBlockFormat(fmt)
                cursor.endEditBlock()
                return
            
            # Backspace na początku elementu listy -> usuń formatowanie listy
            if event.key() == Qt.Key.Key_Backspace and cursor.atBlockStart():
                cursor.beginEditBlock()
                fmt = cursor.blockFormat()
                fmt.setObjectIndex(-1)
                cursor.setBlockFormat(fmt)
                cursor.endEditBlock()
                return
        
        super().keyPressEvent(event)

    def wheelEvent(self, event):
        """Kółko myszy: Zablokowano stary sposób na Ctrl+Scroll."""
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            event.accept()
            return

        super().wheelEvent(event)

    # ── pobieranie obrazków z URL ──

    def loadResource(self, type, name):
        if type == QTextDocument.ResourceType.ImageResource:
            url = name.toString()
            if url.startswith("http") and url not in self._downloading_images:
                self._downloading_images.add(url)
                from data.cloud_repository import ImageDownloadWorker
                worker = ImageDownloadWorker(url)
                self._workers.append(worker)
                worker.finished.connect(self._on_image_downloaded)
                worker.finished.connect(
                    lambda u, d, w=worker: self._workers.remove(w)
                    if w in self._workers else None)
                worker.start()
                return QImage()
        return super().loadResource(type, name)

    def _on_image_downloaded(self, url, data):
        image = QImage()
        image.loadFromData(data)
        if not image.isNull():
            # Dodajemy do cache dokumentu
            self.document().addResource(
                QTextDocument.ResourceType.ImageResource, QUrl(url), image)
            
            # Wymuszamy przerysowanie całego dokumentu, by obrazki "wskoczyły" na miejsce
            self.viewport().update()
            # Oraz drobna zmiana stanu by wymusić re-layout obrazków w tle
            QTimer.singleShot(10, lambda: self.document().markContentsDirty(0, self.document().characterCount()))
            # Aktualizujemy nakładkę jeśli widoczna
            if self.resizer_overlay.isVisible():
                self.resizer_overlay.update_geometry()

    # ── wklejanie obrazków ──

    def canInsertFromMimeData(self, source):
        if source.hasImage() or source.hasFormat("application/x-notatkie-internal-image"):
            return True
        return super().canInsertFromMimeData(source)

    def insertFromMimeData(self, source):
        # Specjalny przypadek: Wewnętrzne przeciąganie obrazka z naszego ResizerOverlay
        if source.hasFormat("application/x-notatkie-internal-image"):
            start_pos = self.textCursor().position()
            super().insertFromMimeData(source)
            self._enforce_align_middle_in_range(start_pos, self.textCursor().position())
            return

        # 1. Pliki lokalne
        if source.hasUrls():
            for url in source.urls():
                if url.isLocalFile():
                    path = url.toLocalFile()
                    ext = path.lower().split('.')[-1]
                    if ext in ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp']:
                        image = QImage(path)
                        if image and not image.isNull():
                            self.upload_and_insert_image(image)
                            return
        
        # 2. Obrazek w schowku (PrintScreen)
        if source.hasImage() and not source.hasHtml():
            image = QImage(source.imageData())
            if image and not image.isNull():
                self.upload_and_insert_image(image)
                return

        # 3. Jeśli ma HTML, sprawdzamy czy to nie jest pojedynczy obrazek (np. kopiowany z listy)
        if source.hasHtml():
            html = source.html()
            # Szukamy fragmentu między komentarzami
            match = re.search(r'<!--\s*StartFragment\s*-->(.*)<!--\s*EndFragment\s*-->', html, re.DOTALL | re.IGNORECASE)
            fragment = match.group(1) if match else html
            
            # Czy to "czysty" obrazek (może być w <li> lub <p>)
            img_tag_match = re.search(r'<img[^>]+>', fragment, re.IGNORECASE)
            # Sprawdzamy czy jest tekst poza tagami
            text_content = re.sub(r'<[^>]+>', '', fragment)
            text_content = re.sub(r'&\w+;', '', text_content).strip()
            
            if img_tag_match and not text_content:
                img_tag = img_tag_match.group(0)
                src_match = re.search(r'src=["\']([^"\']+)["\']', img_tag, re.IGNORECASE)
                if src_match:
                    src = src_match.group(1)
                    fmt = QTextImageFormat()
                    fmt.setName(src)
                    # Wymiary
                    w_m = re.search(r'width=["\'](\d+)["\']', img_tag, re.IGNORECASE)
                    h_m = re.search(r'height=["\'](\d+)["\']', img_tag, re.IGNORECASE)
                    if w_m: fmt.setWidth(float(w_m.group(1)))
                    if h_m: fmt.setHeight(float(h_m.group(1)))
                    
                    fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
                    self.textCursor().insertImage(fmt)
                    return

        # 4. Standardowa obsługa
        start_pos = self.textCursor().position()
        super().insertFromMimeData(source)
        self._enforce_align_middle_in_range(start_pos, self.textCursor().position())

    def dragMoveEvent(self, event):
        super().dragMoveEvent(event)
        if event.mimeData().hasFormat("application/x-notatkie-internal-image") or event.mimeData().hasImage():
            x = event.position().x()
            vw = self.viewport().width()
            page_width = 794
            margin = (vw - page_width) // 2 if vw > page_width + 40 else 20
            
            # Snap to margins
            if abs(x - margin) < 30: self._guide_x = margin; self._guide_align = "left"
            elif abs(x - (margin + page_width)) < 30: self._guide_x = margin + page_width; self._guide_align = "right"
            elif abs(x - vw / 2) < 30: self._guide_x = vw / 2; self._guide_align = "center"
            else: self._guide_x = None; self._guide_align = None
            self.viewport().update()

    def dragLeaveEvent(self, event):
        self._guide_x = None
        self._guide_align = None
        super().dragLeaveEvent(event)
        self.viewport().update()

    def dropEvent(self, event):
        align = getattr(self, '_guide_align', None)
        self._guide_x = None
        self._guide_align = None
        self.viewport().update()
        
        super().dropEvent(event)
        
        # If snapped to left/right, apply float!
        # Actually, standard insertFromMimeData will insert it at the cursor.
        # We can find the newly inserted image and set its CSS float if needed.
        # But QTextEdit format doesn't support float. We will just use block alignment for now.
        if align:
            cursor = self.textCursor()
            fmt = cursor.blockFormat()
            if align == "left": fmt.setAlignment(Qt.AlignmentFlag.AlignLeft)
            elif align == "right": fmt.setAlignment(Qt.AlignmentFlag.AlignRight)
            elif align == "center": fmt.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cursor.setBlockFormat(fmt)

    def paintEvent(self, event):
        super().paintEvent(event)
        if getattr(self, '_guide_x', None) is not None:
            painter = QPainter(self.viewport())
            pen = QPen(QColor(0, 200, 0)) # Zielona linia jak w Wordzie
            pen.setWidth(2)
            painter.setPen(pen)
            painter.drawLine(int(self._guide_x), 0, int(self._guide_x), self.viewport().height())

    def _enforce_align_middle_in_range(self, start_pos, end_pos):
        from PyQt6.QtGui import QTextCharFormat
        c = QTextCursor(self.document())
        c.setPosition(start_pos)
        c.beginEditBlock()
        while c.position() < end_pos and not c.atEnd():
            c.movePosition(QTextCursor.MoveOperation.NextCharacter, QTextCursor.MoveMode.KeepAnchor)
            fmt = c.charFormat()
            if fmt.isImageFormat():
                img_fmt = fmt.toImageFormat()
                if img_fmt.verticalAlignment() != QTextCharFormat.VerticalAlignment.AlignMiddle:
                    img_fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
                    c.setCharFormat(img_fmt)
            c.setPosition(c.position())
        c.endEditBlock()

    # ── upload obrazka ──

    def upload_and_insert_image(self, image):
        if image.width() > 800:
            image = image.scaledToWidth(
                800, Qt.TransformationMode.SmoothTransformation)
        ba = QByteArray()
        buffer = QBuffer(ba)
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        image.save(buffer, "JPG", 70)
        img_data = buffer.data().data()

        cursor = self.textCursor()
        cursor.insertText("[Wgrywanie obrazka...]")

        from data.cloud_repository import ImageUploadWorker
        worker = ImageUploadWorker(img_data, "upload.jpg")
        self._workers.append(worker)
        worker.finished.connect(
            lambda success, result, img=image:
            self._on_image_uploaded(success, result, img))
        worker.finished.connect(
            lambda success, result, w=worker: self._workers.remove(w)
            if w in self._workers else None)
        worker.start()

    def _on_image_uploaded(self, success, result, image):
        if success:
            self.document().addResource(
                QTextDocument.ResourceType.ImageResource, QUrl(result), image)

        cursor = self.textCursor()
        cursor.setPosition(0)
        found_cursor = self.document().find("[Wgrywanie obrazka...]", cursor)

        if not found_cursor.isNull():
            found_cursor.removeSelectedText()
            if success:
                fmt = QTextImageFormat()
                fmt.setName(result)
                fmt.setWidth(image.width())
                fmt.setHeight(image.height())
                from PyQt6.QtGui import QTextCharFormat
                fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
                found_cursor.insertImage(fmt)
                found_cursor.insertText(" ")
        elif success:
            fmt = QTextImageFormat()
            fmt.setName(result)
            fmt.setWidth(image.width())
            fmt.setHeight(image.height())
            from PyQt6.QtGui import QTextCharFormat
            fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
            self.textCursor().insertImage(fmt)

        if not success:
            QMessageBox.warning(
                self, "Błąd", f"Nie udało się wgrać zdjęcia:\n{result}")
            fmt.setName(result)
            fmt.setWidth(image.width())
            fmt.setHeight(image.height())
            from PyQt6.QtGui import QTextCharFormat
            fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
            self.textCursor().insertImage(fmt)

        if not success:
            QMessageBox.warning(
                self, "Błąd", f"Nie udało się wgrać zdjęcia:\n{result}")
