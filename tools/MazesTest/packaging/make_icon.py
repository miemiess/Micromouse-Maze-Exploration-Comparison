"""生成上位机图标 tools/MazesTest/app/icon.png（1024 × 1024）：深色圆角底、浅色迷宫墙、紫色规划路线、红色电脑鼠。

    python tools/MazesTest/packaging/make_icon.py

窗口图标直接使用这张 PNG；打包时 PyInstaller 借助 Pillow 把它转成 Windows 的 .ico 和 macOS 的 .icns。
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPainterPath, QPen  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "app" / "icon.png"
SIZE = 1024
MARGIN = 100          # macOS 图标网格：内容区约 824 px，四周留白
GRID = 5              # 5 × 5 的示意迷宫
# 墙：(x1, y1, x2, y2)，格子坐标，原点在左上角；外框单独画。
WALLS = [(1, 0, 1, 2), (2, 1, 4, 1), (3, 1, 3, 2), (0, 3, 2, 3), (2, 2, 2, 4),
         (3, 3, 5, 3), (4, 2, 4, 3), (1, 4, 1, 5), (3, 4, 3, 5)]
ROUTE = [(0.5, 4.5), (0.5, 3.5), (1.5, 3.5), (1.5, 4.5), (2.5, 4.5), (2.5, 2.5)]  # 起点 → 中央目标，不穿墙


def draw(painter: QPainter) -> None:
    """在 SIZE × SIZE 画布上画图标。"""
    body = QRectF(MARGIN, MARGIN, SIZE - 2 * MARGIN, SIZE - 2 * MARGIN)
    gradient = QLinearGradient(body.topLeft(), body.bottomRight())
    gradient.setColorAt(0, QColor("#24324f"))
    gradient.setColorAt(1, QColor("#121b2e"))
    shape = QPainterPath()
    shape.addRoundedRect(body, 185, 185)
    painter.fillPath(shape, gradient)

    inset = 120
    maze = body.adjusted(inset, inset, -inset, -inset)
    cell = maze.width() / GRID

    def point(x: float, y: float) -> QPointF:
        return QPointF(maze.left() + x * cell, maze.top() + y * cell)

    goal = QRectF(point(2, 2), point(3, 3)).adjusted(14, 14, -14, -14)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#ffd6a5"))
    painter.drawRoundedRect(goal, 22, 22)

    route = QPen(QColor("#a06cf0"), 30, Qt.DashLine, Qt.RoundCap, Qt.RoundJoin)
    route.setDashPattern([1.2, 1.3])
    painter.setPen(route)
    path = QPainterPath(point(*ROUTE[0]))
    for x, y in ROUTE[1:]:
        path.lineTo(point(x, y))
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(path)

    painter.setPen(QPen(QColor("#e9eef6"), 34, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.drawRect(maze)
    for x1, y1, x2, y2 in WALLS:
        painter.drawLine(point(x1, y1), point(x2, y2))

    painter.setPen(QPen(QColor("#ffffff"), 10))
    painter.setBrush(QColor("#e63946"))
    painter.drawEllipse(point(0.5, 4.5), cell * 0.3, cell * 0.3)


def main() -> int:
    """渲染并保存图标。"""
    app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])  # noqa: F841  QPainter 需要
    image = QImage(SIZE, SIZE, QImage.Format_ARGB32_Premultiplied)
    image.fill(Qt.transparent)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.Antialiasing)
    draw(painter)
    painter.end()
    if not image.save(str(OUT)):
        sys.exit(f"cannot write {OUT}")
    print(OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
