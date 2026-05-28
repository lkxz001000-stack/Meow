"""退出确认对话框

关闭主界面时弹出，提供三个选项：
- 保存并退出
- 不保存直接退出
- 取消
"""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine


class ExitConfirmDialog(QDialog):
    """退出确认对话框"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self._result = "cancel"
        self.setWindowTitle("退出游戏")
        self.setFixedSize(350, 180)
        self.setStyleSheet("""
            QDialog { background-color: #FFF8F0; }
            QLabel { font-size: 14px; color: #333; }
            QPushButton {
                border: none; border-radius: 8px; padding: 10px 20px;
                font-size: 13px; font-weight: bold; min-width: 90px;
            }
        """)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        label = QLabel("是否保存当前进度？")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        btn_save = QPushButton("保存并退出")
        btn_save.setStyleSheet("background-color: #E88D67; color: white;")
        btn_save.clicked.connect(self._save_and_exit)
        btn_row.addWidget(btn_save)

        btn_no_save = QPushButton("不保存退出")
        btn_no_save.setStyleSheet("background-color: #BDBDBD; color: white;")
        btn_no_save.clicked.connect(self._exit_without_save)
        btn_row.addWidget(btn_no_save)

        btn_cancel = QPushButton("取消")
        btn_cancel.setStyleSheet("background-color: #E0D0C0; color: #5D4037;")
        btn_cancel.clicked.connect(self._cancel)
        btn_row.addWidget(btn_cancel)

        layout.addLayout(btn_row)

    def _save_and_exit(self) -> None:
        self.engine.save_game()
        self.accept()

    def _exit_without_save(self) -> None:
        self.accept()

    def _cancel(self) -> None:
        self.reject()
