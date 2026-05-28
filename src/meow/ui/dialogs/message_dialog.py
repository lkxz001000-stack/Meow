"""通用消息对话框

提供简单的信息提示和确认对话框的便捷方法。
"""

from PySide6.QtWidgets import QMessageBox


def show_info(parent, title: str, message: str) -> None:
    """显示信息提示"""
    QMessageBox.information(parent, title, message)


def show_warning(parent, title: str, message: str) -> None:
    """显示警告提示"""
    QMessageBox.warning(parent, title, message)


def confirm(parent, title: str, message: str) -> bool:
    """显示确认对话框，返回是否确认"""
    reply = QMessageBox.question(
        parent, title, message,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
    )
    return reply == QMessageBox.StandardButton.Yes
