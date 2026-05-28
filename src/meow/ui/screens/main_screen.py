"""主界面

游戏核心界面，包含：
- 顶部资源栏（等级、经验、金币、喵星入口）
- 中部猫咪网格（养猫栏位）
- 底部导航栏（商店、仓库、图鉴、日志、说明）
"""

import logging

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGridLayout, QLabel, QMessageBox, QInputDialog,
)
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.ui.widgets.resource_bar import ResourceBar
from meow.ui.widgets.nav_bar import NavBar
from meow.ui.widgets.cat_card import CatCard, EmptySlotCard
from meow.ui.dialogs.cat_detail_modal import CatDetailModal
from meow.ui.dialogs.exit_confirm_dialog import ExitConfirmDialog

logger = logging.getLogger(__name__)


class MainScreen(QWidget):
    """主界面

    组装资源栏、猫咪网格和导航栏，连接游戏引擎信号。
    """

    def __init__(self, engine: GameEngine, app_controller):
        super().__init__()
        self.engine = engine
        self.app = app_controller
        self._cat_cards: list[CatCard] = []
        self._slot_cards: list[EmptySlotCard] = []
        self._setup_ui()
        self._connect_signals()
        self._refresh()

    def _setup_ui(self) -> None:
        self.setWindowTitle("Meow - 猫猫挂机养成")
        self.setMinimumSize(640, 700)
        self.setStyleSheet("""
            QWidget#main_bg {
                background-color: #FFF8F0;
            }
        """)
        self.setObjectName("main_bg")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 顶部资源栏
        self._resource_bar = ResourceBar()
        layout.addWidget(self._resource_bar)

        # 中部猫咪网格区域
        grid_container = QWidget()
        grid_container.setObjectName("main_bg")
        self._grid_layout = QGridLayout(grid_container)
        self._grid_layout.setSpacing(12)
        self._grid_layout.setContentsMargins(20, 20, 20, 20)
        layout.addWidget(grid_container, stretch=1)

        # 预创建猫咪卡片（最多支持 20 个栏位）
        for i in range(20):
            card = CatCard()
            card.clicked.connect(self._on_cat_clicked)
            self._cat_cards.append(card)

        # 预创建空栏位卡片
        for i in range(20):
            slot = EmptySlotCard()
            slot.clicked.connect(self._on_empty_slot_clicked)
            self._slot_cards.append(slot)

        # 底部导航栏
        self._nav_bar = NavBar()
        layout.addWidget(self._nav_bar)

    def _connect_signals(self) -> None:
        """连接游戏引擎信号和 UI 事件"""
        # 引擎信号
        self.engine.tick_completed.connect(self._refresh)
        self.engine.cat_died.connect(self._on_cat_died)
        self.engine.level_up.connect(self._on_level_up)
        self.engine.error_message.connect(self._on_error)

        # 导航栏
        self._nav_bar.shop_clicked.connect(self._open_shop)
        self._nav_bar.inventory_clicked.connect(self._open_inventory)
        self._nav_bar.codex_clicked.connect(self._open_codex)
        self._nav_bar.log_clicked.connect(self._open_log)
        self._nav_bar.help_clicked.connect(self._open_help)

        # 资源栏
        self._resource_bar.planet_clicked.connect(self._open_planet)

    def _refresh(self) -> None:
        """每 tick 刷新界面"""
        player = self.engine.player
        if player is None:
            return

        # 刷新资源栏
        self._resource_bar.update_data(
            level=player.level,
            exp=player.exp,
            exp_required=player.exp_to_next_level,
            gold=player.gold,
        )
        self._resource_bar.set_planet_tooltip(
            count=player.cats_sent_to_planet,
            bonus_pct=player.planet_bonus * 100,
        )

        # 刷新猫咪网格
        living = player.living_cats
        for i in range(player.cat_slots):
            row, col = divmod(i, 4)
            if i < len(living):
                # 显示猫咪卡片
                card = self._cat_cards[i]
                card.set_cat(living[i])
                self._grid_layout.addWidget(card, row, col)
                card.show()
            else:
                # 显示空栏位
                slot = self._slot_cards[i]
                self._grid_layout.addWidget(slot, row, col)
                slot.show()

        # 隐藏多余的卡片
        for i in range(player.cat_slots, 20):
            self._cat_cards[i].hide()
            self._slot_cards[i].hide()

    def _on_cat_clicked(self, cat_id: str) -> None:
        """猫咪卡片被点击，打开详情模态窗口"""
        modal = CatDetailModal(self.engine, cat_id, self)
        modal.exec()
        self._refresh()

    def _on_empty_slot_clicked(self) -> None:
        """空栏位被点击，尝试购买新栏位或购买猫咪"""
        player = self.engine.player
        if player is None:
            return

        from meow.systems.economy import EconomySystem

        # 如果当前栏位已满，提示购买新栏位
        if len(player.living_cats) >= player.cat_slots:
            if EconomySystem.can_buy_slot(player.cat_slots):
                cost = EconomySystem.calculate_slot_cost(player.cat_slots)
                reply = QMessageBox.question(
                    self, "解锁栏位",
                    f"花费 {cost} 金币解锁新的养猫栏位？\n当前金币: {player.gold}",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reply == QMessageBox.StandardButton.Yes:
                    self.engine.buy_slot()
            else:
                QMessageBox.information(self, "提示", "已达最大栏位数")
            return

        # 栏位有空余，提示购买猫咪
        self._open_shop()

    def _on_cat_died(self, cat_id: str) -> None:
        """猫咪死亡通知"""
        QMessageBox.information(self, "猫咪离世", "一只猫咪因健康耗尽不幸离世了...")
        self._refresh()

    def _on_level_up(self, new_level: int) -> None:
        """玩家升级通知"""
        QMessageBox.information(self, "升级！", f"恭喜！你升到了 {new_level} 级！")
        self._refresh()

    def _on_error(self, message: str) -> None:
        """错误提示"""
        QMessageBox.warning(self, "提示", message)

    # ----------------------------------------------------------
    # 导航栏面板打开
    # ----------------------------------------------------------

    def _open_shop(self) -> None:
        from meow.ui.panels.shop_panel import ShopPanel
        panel = ShopPanel(self.engine, self)
        panel.exec()
        self._refresh()

    def _open_inventory(self) -> None:
        from meow.ui.panels.inventory_panel import InventoryPanel
        panel = InventoryPanel(self.engine, self)
        panel.exec()
        self._refresh()

    def _open_codex(self) -> None:
        from meow.ui.panels.codex_panel import CodexPanel
        panel = CodexPanel(self.engine, self)
        panel.exec()

    def _open_log(self) -> None:
        from meow.ui.panels.log_panel import LogPanel
        panel = LogPanel(self.engine, self)
        panel.exec()

    def _open_help(self) -> None:
        from meow.ui.panels.help_panel import HelpPanel
        panel = HelpPanel(self)
        panel.exec()

    def _open_planet(self) -> None:
        from meow.ui.panels.cat_planet_panel import CatPlanetPanel
        panel = CatPlanetPanel(self.engine, self)
        panel.exec()

    def closeEvent(self, event) -> None:
        """关闭窗口时弹出退出确认"""
        dialog = ExitConfirmDialog(self.engine, self)
        result = dialog.exec()
        if result == ExitConfirmDialog.DialogCode.Accepted:
            event.accept()
        else:
            event.ignore()
