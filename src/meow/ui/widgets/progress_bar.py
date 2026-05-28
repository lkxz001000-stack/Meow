"""自定义进度条组件

带颜色编码的进度条：
- 0-30: 红色（危急）
- 30-60: 橙色（警告）
- 60-100: 绿色（健康）
"""

from PySide6.QtWidgets import QProgressBar, QLabel, QHBoxLayout, QWidget
from PySide6.QtCore import Qt


class StatProgressBar(QWidget):
    """带标签和数值的属性进度条

    显示属性名称、当前值/上限和颜色编码的进度条。
    """

    def __init__(self, label: str, max_value: float = 100.0, parent=None):
        super().__init__(parent)
        self._max_value = max_value

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # 属性名称标签
        self._label = QLabel(label)
        self._label.setFixedWidth(35)
        self._label.setStyleSheet("font-size: 11px; color: #666;")
        layout.addWidget(self._label)

        # 进度条
        self._bar = QProgressBar()
        self._bar.setMinimum(0)
        self._bar.setMaximum(100)
        self._bar.setTextVisible(False)
        self._bar.setFixedHeight(12)
        layout.addWidget(self._bar, stretch=1)

        # 数值标签
        self._value_label = QLabel("0/100")
        self._value_label.setFixedWidth(55)
        self._value_label.setStyleSheet("font-size: 11px; color: #666;")
        self._value_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self._value_label)

    def set_value(self, value: float) -> None:
        """更新进度条值并自动调整颜色"""
        clamped = max(0.0, min(self._max_value, value))
        pct = int(clamped / self._max_value * 100)
        self._bar.setValue(pct)
        self._value_label.setText(f"{clamped:.0f}/{self._max_value:.0f}")

        # 根据数值范围设置颜色
        if clamped < 30:
            color = "#E74C3C"  # 红色 - 危急
        elif clamped < 60:
            color = "#F39C12"  # 橙色 - 警告
        else:
            color = "#2ECC71"  # 绿色 - 健康

        self._bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid #DDD;
                border-radius: 5px;
                background: #EEE;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 5px;
            }}
        """)
