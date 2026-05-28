"""欢迎界面

初始界面，提供"新游戏"、"载入游戏"和"退出游戏"三个按钮。
简约温馨风格，居中显示游戏标题。
"""

import logging

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QInputDialog, QMessageBox,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from meow.systems.engine import GameEngine
from meow.systems.save_system import SaveSystem

logger = logging.getLogger(__name__)


class WelcomeScreen(QWidget):
    """欢迎界面

    显示游戏标题和三个功能按钮：新游戏、载入游戏、退出。
    """

    def __init__(self, engine: GameEngine, app_controller):
        super().__init__()
        self.engine = engine
        self.app = app_controller
        self._setup_ui()

    def _setup_ui(self) -> None:
        """构建界面布局"""
        self.setWindowTitle("Meow - 猫猫挂机养成")
        self.setFixedSize(480, 600)
        self.setStyleSheet("""
            QWidget {
                background-color: #FFF8F0;
            }
            QLabel#title {
                color: #E88D67;
                font-size: 48px;
                font-weight: bold;
            }
            QLabel#subtitle {
                color: #B8A9C9;
                font-size: 16px;
            }
            QPushButton {
                background-color: #E88D67;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 40px;
                font-size: 16px;
                font-weight: bold;
                min-width: 200px;
            }
            QPushButton:hover {
                background-color: #D47A56;
            }
            QPushButton:disabled {
                background-color: #CCCCCC;
                color: #888888;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        # 游戏标题
        title = QLabel("Meow")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 副标题
        subtitle = QLabel("猫猫挂机养成")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(40)

        # 新游戏按钮
        btn_new = QPushButton("新游戏")
        btn_new.clicked.connect(self._on_new_game)
        layout.addWidget(btn_new, alignment=Qt.AlignmentFlag.AlignCenter)

        # 载入游戏按钮（无存档时禁用）
        btn_load = QPushButton("载入游戏")
        btn_load.setEnabled(SaveSystem.has_save())
        btn_load.clicked.connect(self._on_load_game)
        layout.addWidget(btn_load, alignment=Qt.AlignmentFlag.AlignCenter)

        # 退出按钮
        btn_exit = QPushButton("退出游戏")
        btn_exit.clicked.connect(self.app.quit)
        layout.addWidget(btn_exit, alignment=Qt.AlignmentFlag.AlignCenter)

    def _on_new_game(self) -> None:
        """新游戏：输入玩家名字后开始"""
        name, ok = QInputDialog.getText(self, "新游戏", "请输入你的名字：", text="猫奴")
        if ok and name.strip():
            self.engine.new_game(name.strip())
            self.app.transition_to_main()

    def _on_load_game(self) -> None:
        """载入游戏"""
        if self.engine.load_game():
            self.app.transition_to_main()
        else:
            QMessageBox.warning(self, "加载失败", "无法加载存档文件。")
