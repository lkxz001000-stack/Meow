"""应用控制器

MeowApp 是顶层应用控制器，负责创建 QApplication、
管理界面切换和协调 GameEngine 与 UI 的连接。
"""

import logging

from PySide6.QtWidgets import QApplication

from meow.systems.engine import GameEngine
from meow.systems.save_system import SaveSystem

logger = logging.getLogger(__name__)


class MeowApp:
    """顶层应用控制器

    管理应用生命周期、界面切换和游戏引擎的绑定。
    """

    def __init__(self):
        self.engine = GameEngine()
        self._welcome_screen = None
        self._main_screen = None

    def show_welcome(self) -> None:
        """显示欢迎界面"""
        from meow.ui.screens.welcome_screen import WelcomeScreen

        self._welcome_screen = WelcomeScreen(self.engine, self)
        self._welcome_screen.show()
        logger.info("欢迎界面已显示")

    def transition_to_main(self) -> None:
        """从欢迎界面切换到主界面"""
        from meow.ui.screens.main_screen import MainScreen

        if self._welcome_screen:
            self._welcome_screen.close()
            self._welcome_screen = None

        self._main_screen = MainScreen(self.engine, self)
        self._main_screen.show()
        self.engine.start()
        logger.info("已切换到主界面，游戏主循环启动")

    def transition_to_welcome(self) -> None:
        """从主界面切换回欢迎界面"""
        self.engine.pause()

        if self._main_screen:
            self._main_screen.close()
            self._main_screen = None

        self.show_welcome()
        logger.info("已切换回欢迎界面")

    def quit(self) -> None:
        """退出应用"""
        self.engine.pause()
        logger.info("游戏退出")
        QApplication.quit()
