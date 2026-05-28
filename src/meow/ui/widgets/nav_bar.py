"""底部导航栏组件

固定在主界面底部，提供前往各功能面板的切换按钮。
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt, Signal


class NavBar(QWidget):
    """底部导航栏

    信号：
    - shop_clicked: 商店按钮
    - inventory_clicked: 仓库按钮
    - codex_clicked: 图鉴按钮
    - log_clicked: 日志按钮
    - help_clicked: 游戏说明按钮
    """

    shop_clicked = Signal()
    inventory_clicked = Signal()
    codex_clicked = Signal()
    log_clicked = Signal()
    help_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(56)
        self.setStyleSheet("""
            QWidget {
                background-color: #F5E6D3;
                border-top: 1px solid #E0D0C0;
            }
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 8px 16px;
                font-size: 13px;
                color: #5D4037;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #E8D5C4;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        buttons = [
            ("商店", self.shop_clicked),
            ("仓库", self.inventory_clicked),
            ("图鉴", self.codex_clicked),
            ("日志", self.log_clicked),
            ("说明", self.help_clicked),
        ]

        for text, signal in buttons:
            btn = QPushButton(text)
            btn.clicked.connect(signal.emit)
            layout.addWidget(btn)
