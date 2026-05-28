"""Meow - 猫猫挂机养成游戏入口"""

import sys
import logging
from pathlib import Path

# 配置日志系统：开发阶段使用 DEBUG 级别，输出到文件和控制台
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(asctime)s] - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("meow.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def main():
    """启动游戏应用"""
    logger.info("Meow 游戏启动中...")

    # 将 src 目录加入模块搜索路径
    src_path = Path(__file__).parent / "src"
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))

    from PySide6.QtWidgets import QApplication
    from meow.ui.app import MeowApp

    app = QApplication(sys.argv)
    meow_app = MeowApp()
    meow_app.show_welcome()
    logger.info("欢迎界面已显示")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
