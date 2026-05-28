"""顶部资源栏组件

显示玩家等级、经验条、金币数量和喵星入口图标。
"""

import logging

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QProgressBar
from PySide6.QtCore import Qt, Signal

logger = logging.getLogger(__name__)


class ResourceBar(QWidget):
    """顶部资源栏

    左侧：玩家等级 + 经验条
    右侧：金币数量
    右上角：喵星入口按钮

    信号：
    - planet_clicked: 喵星按钮被点击
    """

    planet_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(50)
        self.setStyleSheet("""
            QWidget {
                background-color: #F5E6D3;
                border-bottom: 1px solid #E0D0C0;
            }
            QLabel {
                font-size: 13px;
                color: #5D4037;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)

        # 左侧：等级和经验条
        self._level_label = QLabel("Lv.1")
        self._level_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #5D4037;")
        layout.addWidget(self._level_label)

        self._exp_bar = QProgressBar()
        self._exp_bar.setFixedWidth(120)
        self._exp_bar.setFixedHeight(16)
        self._exp_bar.setTextVisible(False)
        self._exp_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #D7CCC8;
                border-radius: 8px;
                background: #EFEBE9;
            }
            QProgressBar::chunk {
                background-color: #81C784;
                border-radius: 8px;
            }
        """)
        layout.addWidget(self._exp_bar)

        self._exp_label = QLabel("0/115")
        layout.addWidget(self._exp_label)

        layout.addStretch()

        # 右侧：金币
        self._gold_label = QLabel("金币: 0")
        self._gold_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F57F17;")
        layout.addWidget(self._gold_label)

        # 喵星入口按钮
        self._planet_btn = QPushButton("喵星")
        self._planet_btn.setFixedSize(50, 36)
        self._planet_btn.setStyleSheet("""
            QPushButton {
                background-color: #CE93D8;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #BA68C8;
            }
        """)
        self._planet_btn.setToolTip("喵星入口")
        self._planet_btn.clicked.connect(self.planet_clicked.emit)
        layout.addWidget(self._planet_btn)

    def update_data(self, level: int, exp: float, exp_required: float, gold: int) -> None:
        """刷新资源栏显示"""
        self._level_label.setText(f"Lv.{level}")

        if exp_required > 0:
            pct = int(exp / exp_required * 100)
            self._exp_bar.setValue(pct)
            self._exp_label.setText(f"{exp:.0f}/{exp_required:.0f}")
        else:
            self._exp_bar.setValue(100)
            self._exp_label.setText("MAX")

        self._gold_label.setText(f"金币: {gold}")

    def set_planet_tooltip(self, count: int, bonus_pct: float) -> None:
        """设置喵星按钮的 tooltip"""
        self._planet_btn.setToolTip(
            f"喵星：{count}/100 只\n"
            f"金币加成: +{bonus_pct:.2f}%"
        )
