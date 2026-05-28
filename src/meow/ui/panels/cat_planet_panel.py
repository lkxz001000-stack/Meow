"""喵星面板

展示喵星概览：已放入猫咪数量、金币加成和各品种分布。
"""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QScrollArea, QWidget, QGridLayout
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.constants import CAT_PLANET_MAX_CATS


class CatPlanetPanel(QDialog):
    """喵星面板"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("喵星")
        self.setMinimumSize(400, 350)
        self.setStyleSheet("QDialog { background-color: #F3E5F5; }")
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        player = self.engine.player
        if player is None:
            return

        # 标题
        title = QLabel("喵星")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #7B1FA2;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # 统计信息
        count = player.cats_sent_to_planet
        bonus = player.planet_bonus * 100

        stats = QLabel(
            f"已入住: {count}/{CAT_PLANET_MAX_CATS} 只\n"
            f"金币加成: +{bonus:.2f}%"
        )
        stats.setStyleSheet("font-size: 15px; color: #333; padding: 10px;")
        stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(stats)

        # 说明
        desc = QLabel("将 5★ 猫咪送入喵星，\n所有猫咪的金币产出 +0.25%/只。")
        desc.setStyleSheet("font-size: 12px; color: #888; padding: 8px;")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)

        layout.addStretch()

        btn_close = QPushButton("关闭")
        btn_close.setStyleSheet("background-color: #CE93D8; color: white; border-radius: 8px; padding: 8px 20px;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)
