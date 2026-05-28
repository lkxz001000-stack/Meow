"""日志面板

显示游戏事件的带时间戳日志列表。
"""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QTextBrowser, QPushButton
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine


class LogPanel(QDialog):
    """日志面板"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("游戏日志")
        self.setMinimumSize(500, 400)
        self.setStyleSheet("QDialog { background-color: #FFF8F0; }")
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        self._text = QTextBrowser()
        self._text.setStyleSheet("""
            QTextBrowser {
                background: #FFF;
                border: 1px solid #E0D0C0;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                color: #555;
            }
        """)
        layout.addWidget(self._text)

        # 加载日志
        if self.engine.player:
            self._text.setHtml("<br>".join(self.engine.player.log_entries))
            # 滚动到底部
            self._text.verticalScrollBar().setValue(
                self._text.verticalScrollBar().maximum()
            )

        # 连接实时日志信号
        self.engine.log_message.connect(self._append_log)

        btn_close = QPushButton("关闭")
        btn_close.setStyleSheet("background-color: #E0D0C0; color: #5D4037; border-radius: 8px; padding: 8px 20px;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)

    def _append_log(self, message: str) -> None:
        """追加一条日志"""
        self._text.append(message)
