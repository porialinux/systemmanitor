from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtWidgets import QWidget

class Sparkline(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.values = []
        self.setMinimumHeight(95)

    def add(self, value):
        self.values.append(max(0.0, min(100.0, float(value))))
        self.values = self.values[-60:]
        self.update()

    def paintEvent(self, event):
        if len(self.values) < 2:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        width, height = self.width(), self.height()
        painter.setPen(QPen(QColor("#183447"), 1))
        for i in range(1, 4):
            y = int(height * i / 4)
            painter.drawLine(0, y, width, y)
        painter.setPen(QPen(QColor("#20e9b4"), 2))
        points = []
        for i, value in enumerate(self.values):
            x = int(i * (width - 4) / max(1, len(self.values) - 1) + 2)
            y = int(height - 3 - value * (height - 6) / 100)
            points.append((x, y))
        for a, b in zip(points, points[1:]):
            painter.drawLine(a[0], a[1], b[0], b[1])
