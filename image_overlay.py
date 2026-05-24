from PyQt6.QtCore import Qt, QRect, QMimeData, QRectF, QUrl, QByteArray, QBuffer, QIODevice
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtGui import QTextCursor, QPainter, QPen, QColor, QDrag, QTextDocument, QImage, QTransform, QTextCharFormat, QPixmap

class ImageResizerOverlay(QWidget):
    def __init__(self, editor):
        super().__init__(editor.viewport())
        self.editor = editor
        self.image_cursor = None
        self.setMouseTracking(True)
        self.hide()
        self.handle_size = 10
        self.active_handle, self.drag_start_pos = None, None
        self.original_rect = QRect()
        self.is_resizing = self.is_dragging = self.is_rotating = False
        self.current_rotation = 0
        self.aspect_ratio = 1.0

    def attach_to_image(self, cursor):
        self.image_cursor = QTextCursor(cursor)
        if not self.image_cursor.hasSelection():
            self.image_cursor.movePosition(QTextCursor.MoveOperation.Right, QTextCursor.MoveMode.KeepAnchor)
        fmt = self.image_cursor.charFormat().toImageFormat()
        self.original_width, self.original_height = fmt.width(), fmt.height()
        if self.original_height > 0:
            self.aspect_ratio = self.original_width / self.original_height
        self.update_geometry()
        self.show()
        self.raise_()

    def detach(self):
        self.image_cursor = None
        self.hide()

    def update_geometry(self):
        if not self.image_cursor or self.is_resizing: return
        fmt = self.image_cursor.charFormat().toImageFormat()
        pos = self.image_cursor.selectionStart()
        block = self.image_cursor.block()
        line = block.layout().lineForTextPosition(pos - block.position())
        vx = line.cursorToX(pos - block.position())[0] + self.editor.document().documentMargin()
        vy = self.editor.document().documentLayout().blockBoundingRect(block).y() + line.y() + (line.height() - fmt.height()) / 2
        self.m_side, self.m_top = self.handle_size, 40
        self.setGeometry(int(vx) - self.m_side, int(vy) - self.m_top, int(fmt.width()) + 2 * self.m_side, int(fmt.height()) + self.m_top + self.m_side)

    def _get_handles(self, m_s, m_t, w, h):
        r = lambda cx, cy: QRectF(cx - self.handle_size/2.0, cy - self.handle_size/2.0, self.handle_size, self.handle_size)
        return {
            'rot': QRectF(m_s + w / 2 - 10, m_t - 35, 20, 20), 'tl': r(m_s, m_t), 't': r(m_s + w / 2, m_t),
            'tr': r(m_s + w, m_t), 'r': r(m_s + w, m_t + h / 2), 'br': r(m_s + w, m_t + h),
            'b': r(m_s + w / 2, m_t + h), 'bl': r(m_s, m_t + h), 'l': r(m_s, m_t + h / 2)
        }

    def paintEvent(self, event):
        if not self.image_cursor: return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        m_s, m_t = self.m_side, self.m_top
        w, h = self.width() - 2 * m_s, self.height() - m_t - m_s
        cx, cy = m_s + w / 2, m_t + h / 2
        painter.save()
        if self.is_rotating and self.current_rotation != 0:
            painter.translate(cx, cy); painter.rotate(self.current_rotation); painter.translate(-cx, -cy)
        pen = QPen(QColor(140, 140, 140)); pen.setWidth(1); pen.setStyle(Qt.PenStyle.SolidLine)
        painter.setPen(pen); painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(m_s, m_t, int(w), int(h))
        painter.drawLine(int(cx), int(m_t), int(cx), int(m_t - 20))
        painter.setBrush(QColor(100, 200, 100)); painter.drawEllipse(QRectF(cx - 5, m_t - 25, 10, 10))
        painter.setBrush(QColor(255, 255, 255)); painter.setPen(QPen(QColor(120, 120, 120), 1))
        for key, rect in self._get_handles(m_s, m_t, w, h).items():
            if key != 'rot': painter.drawEllipse(rect)
        painter.restore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            m_s, m_t = self.m_side, self.m_top
            w, h = self.width() - 2 * m_s, self.height() - m_t - m_s
            for key, rect in self._get_handles(m_s, m_t, w, h).items():
                if rect.contains(event.position()):
                    self.active_handle, self.drag_start_pos, self.original_rect = key, event.globalPosition(), self.geometry()
                    if key == 'rot': self.is_rotating, self.current_rotation = True, 0
                    else: self.is_resizing = True
                    return
            if QRect(int(m_s), int(m_t), int(w), int(h)).contains(event.position().toPoint()):
                self.is_dragging, self.drag_start_pos = True, event.globalPosition()
        else: event.ignore()

    def mouseMoveEvent(self, event):
        m_s, m_t = self.m_side, self.m_top
        w, h = self.width() - 2 * m_s, self.height() - m_t - m_s
        if not self.is_resizing and not self.is_dragging and not self.is_rotating:
            c = Qt.CursorShape.ArrowCursor
            for k, r in self._get_handles(m_s, m_t, w, h).items():
                if r.contains(event.position()):
                    c = Qt.CursorShape.PointingHandCursor if k == 'rot' else Qt.CursorShape.SizeFDiagCursor if k in ('tl', 'br') else Qt.CursorShape.SizeBDiagCursor if k in ('tr', 'bl') else Qt.CursorShape.SizeHorCursor if k in ('l', 'r') else Qt.CursorShape.SizeVerCursor
                    break
            if c == Qt.CursorShape.ArrowCursor and QRect(int(m_s), int(m_t), int(w), int(h)).contains(event.position().toPoint()):
                c = Qt.CursorShape.OpenHandCursor
            self.setCursor(c)
        if self.is_rotating:
            import math
            angle = math.degrees(math.atan2(event.position().y() - (m_t + h / 2), event.position().x() - (m_s + w / 2))) + 90
            if QApplication.keyboardModifiers() & Qt.KeyboardModifier.ShiftModifier: angle = round(angle / 15.0) * 15.0
            self.current_rotation = angle
            self.update()
        elif self.is_resizing:
            dx, dy = (event.globalPosition() - self.drag_start_pos).x(), (event.globalPosition() - self.drag_start_pos).y()
            new_x, new_y, new_w, new_h = self.original_rect.x(), self.original_rect.y(), self.original_rect.width(), self.original_rect.height()
            if 'r' in self.active_handle: new_w += dx
            if 'l' in self.active_handle: new_x += dx; new_w -= dx
            if 'b' in self.active_handle: new_h += dy
            if 't' in self.active_handle: new_y += dy; new_h -= dy
            if self.active_handle in ('tl', 'tr', 'bl', 'br'):
                image_w, image_h = max(20, new_w - 2 * self.m_side), max(20, new_h - m_t - self.m_side)
                if abs(dx) > abs(dy): image_h = image_w / self.aspect_ratio
                else: image_w = image_h * self.aspect_ratio
                new_w, new_h = image_w + 2 * self.m_side, image_h + m_t + self.m_side
                if 'l' in self.active_handle: new_x = self.original_rect.right() - new_w + 1
                if 't' in self.active_handle: new_y = self.original_rect.bottom() - new_h + 1
            if new_w - 2 * self.m_side < 20:
                new_x += (new_w - 2 * self.m_side) - 20 if 'l' in self.active_handle else 0
                new_w = 20 + 2 * self.m_side
            if new_h - m_t - self.m_side < 20:
                new_y += (new_h - m_t - self.m_side) - 20 if 't' in self.active_handle else 0
                new_h = 20 + m_t + self.m_side
            self.setGeometry(int(new_x), int(new_y), int(new_w), int(new_h))
        elif self.is_dragging and (event.globalPosition().toPoint() - self.drag_start_pos.toPoint()).manhattanLength() > QApplication.startDragDistance():
            self.start_drag()

    def mouseReleaseEvent(self, event):
        if self.is_rotating:
            self.is_rotating = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            if self.current_rotation != 0: self._apply_rotation(); self.current_rotation = 0
            self.update()
        elif self.is_resizing:
            self.is_resizing = False
            self._apply_new_size(self.width() - 2 * self.m_side, self.height() - self.m_top - self.m_side)
        if self.is_dragging:
            self.is_dragging = False; self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.active_handle = None

    def _apply_rotation(self):
        if not self.image_cursor: return
        fmt = self.image_cursor.charFormat().toImageFormat()
        img = self.editor.document().resource(QTextDocument.ResourceType.ImageResource, QUrl(fmt.name()))
        if isinstance(img, QImage) and not img.isNull():
            sc_x, sc_y = fmt.width() / float(img.width() or 1), fmt.height() / float(img.height() or 1)
            rotated_img = img.transformed(QTransform().rotate(self.current_rotation), Qt.TransformationMode.SmoothTransformation)
            ba = QByteArray(); buf = QBuffer(ba); buf.open(QIODevice.OpenModeFlag.WriteOnly)
            rotated_img.save(buf, "PNG")
            new_name = f"data:image/png;base64,{ba.toBase64().data().decode()}"
            self.editor.document().addResource(QTextDocument.ResourceType.ImageResource, QUrl(new_name), rotated_img)
            fmt.setName(new_name)
            fmt.setWidth(rotated_img.width() * sc_x); fmt.setHeight(rotated_img.height() * sc_y)
            fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
            self.image_cursor.setCharFormat(fmt)
            self.original_width, self.original_height = rotated_img.width(), rotated_img.height()
            if self.original_height > 0: self.aspect_ratio = self.original_width / self.original_height
            self.update_geometry()

    def mouseDoubleClickEvent(self, event):
        if self.image_cursor: self.editor.setTextCursor(self.image_cursor); self.detach()

    def _apply_new_size(self, w, h):
        if not self.image_cursor: return
        fmt = self.image_cursor.charFormat().toImageFormat()
        fmt.setWidth(w); fmt.setHeight(h)
        fmt.setVerticalAlignment(QTextCharFormat.VerticalAlignment.AlignMiddle)
        self.image_cursor.setCharFormat(fmt)
        self.update_geometry()

    def start_drag(self):
        self.is_dragging = False
        drag = QDrag(self.editor)
        mime_data = QMimeData()
        fmt = self.image_cursor.charFormat().toImageFormat()
        mime_data.setHtml(f'<img src="{fmt.name()}" width="{fmt.width()}" height="{fmt.height()}" />')
        mime_data.setData("application/x-notatkie-internal-image", b"1")
        img = self.editor.document().resource(QTextDocument.ResourceType.ImageResource, QUrl(fmt.name()))
        if isinstance(img, QImage) and not img.isNull():
            pixmap = QPixmap.fromImage(img)
            if pixmap.width() > 200: pixmap = pixmap.scaledToWidth(200, Qt.TransformationMode.SmoothTransformation)
            drag.setPixmap(pixmap)
        drag.setMimeData(mime_data)
        self.hide()
        if drag.exec(Qt.DropAction.MoveAction | Qt.DropAction.CopyAction, Qt.DropAction.MoveAction) == Qt.DropAction.MoveAction:
            self.image_cursor.removeSelectedText()
        self.detach()
