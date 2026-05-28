"""猫咪栏位卡片组件

在主界面网格中展示单只猫咪的缩略信息：
品种颜色块、名字、星级和三个迷你状态条。
点击打开猫咪详情模态窗口。
"""

import logging

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPainter

from meow.models.cat import Cat
from meow.data_loader import get_breed_by_id, load_cat_breeds
from meow.ui.widgets.star_display import StarDisplay
from meow.ui.image_loader import load_cat_image

logger = logging.getLogger(__name__)


class CatColorBlock(QWidget):
    """品种颜色块，替代猫咪图片"""

    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self.setFixedSize(80, 80)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(self._color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 12, 12)
        painter.end()


class CatCard(QWidget):
    """猫咪栏位卡片

    信号：
    - clicked(cat_id): 卡片被点击时发射
    """

    clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._cat: Cat | None = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setFixedSize(140, 180)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            CatCard {
                background-color: #FFFFFF;
                border: 1px solid #E0D0C0;
                border-radius: 12px;
            }
            CatCard:hover {
                border: 2px solid #E88D67;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 品种图片（有图片时显示，否则回退到颜色块）
        self._image_label = QLabel()
        self._image_label.setFixedSize(80, 80)
        self._image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_label.hide()
        layout.addWidget(self._image_label, alignment=Qt.AlignmentFlag.AlignCenter)

        # 品种颜色块（占位图，无图片时显示）
        self._color_block = CatColorBlock("#CCCCCC")
        layout.addWidget(self._color_block, alignment=Qt.AlignmentFlag.AlignCenter)

        # 名字
        self._name_label = QLabel("--")
        self._name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._name_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #333;")
        layout.addWidget(self._name_label)

        # 星级
        self._star_display = StarDisplay()
        layout.addWidget(self._star_display, alignment=Qt.AlignmentFlag.AlignCenter)

        # 迷你状态条（简化显示）
        self._status_label = QLabel("")
        self._status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._status_label.setStyleSheet("font-size: 10px; color: #999;")
        layout.addWidget(self._status_label)

    def set_cat(self, cat: Cat | None) -> None:
        """设置卡片显示的猫咪数据"""
        self._cat = cat

        if cat is None or not cat.is_alive:
            self._name_label.setText("--")
            self._star_display.set_stars(1)
            self._status_label.setText("")
            self._image_label.hide()
            self._color_block.show()
            self._color_block._color = QColor("#EEEEEE")
            self._color_block.update()
            return

        # 更新品种图片或颜色
        breeds = load_cat_breeds()
        breed = get_breed_by_id(breeds, cat.breed_id)
        color = breed.base_color if breed else "#888888"

        pixmap = None
        if breed:
            pixmap = load_cat_image(breed, cat.maturity_stage.value, (80, 80))

        if pixmap:
            self._image_label.setPixmap(pixmap)
            self._image_label.show()
            self._color_block.hide()
        else:
            self._image_label.hide()
            self._color_block.show()
            self._color_block._color = QColor(color)
            self._color_block.update()

        # 更新文字信息
        self._name_label.setText(cat.name)
        self._star_display.set_stars(cat.star_rating)

        # 状态概要
        h = cat.hunger
        m = cat.mood
        hp = cat.health
        self._status_label.setText(f"食{h:.0f} 心{m:.0f} 健{hp:.0f}")

    def mousePressEvent(self, event) -> None:
        if self._cat and self._cat.is_alive:
            self.clicked.emit(self._cat.cat_id)


class EmptySlotCard(QWidget):
    """空栏位卡片，显示 "+" 按钮

    信号：
    - clicked: 被点击时发射
    """

    clicked = Signal()

    def __init__(self, locked: bool = False, parent=None):
        super().__init__(parent)
        self._locked = locked
        self.setFixedSize(140, 180)
        self.setCursor(Qt.CursorShape.PointingHandCursor if not locked else Qt.CursorShape.ArrowCursor)

        self.setStyleSheet("""
            EmptySlotCard {
                background-color: #F5F5F5;
                border: 2px dashed #CCC;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if locked:
            label = QLabel("🔒")
            label.setStyleSheet("font-size: 24px; color: #AAA;")
        else:
            label = QLabel("+")
            label.setStyleSheet("font-size: 32px; color: #CCC;")

        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

    def mousePressEvent(self, event) -> None:
        if not self._locked:
            self.clicked.emit()
