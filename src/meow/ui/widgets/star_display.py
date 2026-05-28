"""星级展示组件

以星形符号显示猫咪的星级（1-5★）。
"""

from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt


class StarDisplay(QLabel):
    """星级显示标签

    使用 ★ 和 ☆ 符号表示当前星级。
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("font-size: 16px; color: #F1C40F;")
        self.set_stars(1)

    def set_stars(self, rating: int) -> None:
        """设置显示的星级（1-5）"""
        rating = max(1, min(5, rating))
        filled = "★" * rating
        empty = "☆" * (5 - rating)
        self.setText(filled + empty)
