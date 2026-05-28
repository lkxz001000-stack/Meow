"""猫咪详情模态窗口

点击主界面猫咪栏位时弹出，展示：
- 猫咪大图/颜色块、名字（可编辑）、星级和成熟阶段
- 属性进度条（饱食度、心情值、健康值、星级经验）
- 互动按钮（喂食、玩耍、抚摸、救护）
- 处置按钮（卖出、送入喵星）
"""

import logging

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QMessageBox, QLineEdit, QGroupBox, QGridLayout, QWidget,
)
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.models.cat import Cat
from meow.data_loader import get_breed_by_id, load_cat_breeds, get_item_by_id
from meow.ui.widgets.progress_bar import StatProgressBar
from meow.ui.widgets.star_display import StarDisplay
from meow.ui.image_loader import load_cat_image
from meow.constants import ItemCategory

logger = logging.getLogger(__name__)


class CatDetailModal(QDialog):
    """猫咪详情模态窗口"""

    def __init__(self, engine: GameEngine, cat_id: str, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.cat_id = cat_id
        self.setWindowTitle("猫咪详情")
        self.setMinimumSize(420, 550)
        self.setStyleSheet("""
            QDialog {
                background-color: #FFF8F0;
            }
            QLabel {
                color: #333;
            }
            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QGroupBox {
                font-size: 13px;
                font-weight: bold;
                color: #5D4037;
                border: 1px solid #E0D0C0;
                border-radius: 8px;
                margin-top: 8px;
                padding-top: 16px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """)
        self._setup_ui()
        self._refresh()

    def _get_cat(self) -> Cat | None:
        return self.engine.player.get_cat(self.cat_id) if self.engine.player else None

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        # === 头部信息区 ===
        header = QHBoxLayout()

        # 品种颜色块
        self._color_label = QLabel()
        self._color_label.setFixedSize(80, 80)
        header.addWidget(self._color_label)

        # 名字和星级
        info_layout = QVBoxLayout()

        name_row = QHBoxLayout()
        self._name_edit = QLineEdit()
        self._name_edit.setStyleSheet("font-size: 18px; font-weight: bold; border: 1px solid #DDD; border-radius: 6px; padding: 4px 8px;")
        self._name_edit.editingFinished.connect(self._on_name_changed)
        name_row.addWidget(self._name_edit)
        info_layout.addLayout(name_row)

        self._star_display = StarDisplay()
        info_layout.addWidget(self._star_display)

        self._stage_label = QLabel("")
        self._stage_label.setStyleSheet("font-size: 12px; color: #888;")
        info_layout.addWidget(self._stage_label)

        header.addLayout(info_layout)
        header.addStretch()
        layout.addLayout(header)

        # === 核心数值仪表盘 ===
        stats_group = QGroupBox("状态")
        stats_layout = QVBoxLayout(stats_group)

        self._hunger_bar = StatProgressBar("饱食")
        self._mood_bar = StatProgressBar("心情")
        self._health_bar = StatProgressBar("健康")
        self._exp_bar = StatProgressBar("经验")

        stats_layout.addWidget(self._hunger_bar)
        stats_layout.addWidget(self._mood_bar)
        stats_layout.addWidget(self._health_bar)
        stats_layout.addWidget(self._exp_bar)
        layout.addWidget(stats_group)

        # === 互动操作区 ===
        actions_group = QGroupBox("互动")
        actions_layout = QGridLayout(actions_group)

        # 物品选择下拉框
        self._item_combo = QComboBox()
        self._item_combo.setStyleSheet("padding: 6px; border: 1px solid #DDD; border-radius: 6px;")
        actions_layout.addWidget(QLabel("选择物品:"), 0, 0, 1, 2)
        actions_layout.addWidget(self._item_combo, 0, 2, 1, 2)

        # 喂食按钮
        btn_feed = QPushButton("喂食")
        btn_feed.setStyleSheet("background-color: #FFB74D; color: white;")
        btn_feed.clicked.connect(self._on_feed)
        actions_layout.addWidget(btn_feed, 1, 0)

        # 玩耍按钮
        btn_play = QPushButton("玩耍")
        btn_play.setStyleSheet("background-color: #81C784; color: white;")
        btn_play.clicked.connect(self._on_play)
        actions_layout.addWidget(btn_play, 1, 1)

        # 抚摸按钮（无消耗）
        btn_pet = QPushButton("抚摸")
        btn_pet.setStyleSheet("background-color: #90CAF9; color: white;")
        btn_pet.clicked.connect(self._on_pet)
        actions_layout.addWidget(btn_pet, 1, 2)

        # 救护按钮
        btn_heal = QPushButton("救护")
        btn_heal.setStyleSheet("background-color: #EF9A9A; color: white;")
        btn_heal.clicked.connect(self._on_heal)
        actions_layout.addWidget(btn_heal, 1, 3)

        layout.addWidget(actions_group)

        # === 处置功能区 ===
        dispose_layout = QHBoxLayout()

        btn_sell = QPushButton("卖出此猫")
        btn_sell.setStyleSheet("background-color: #BDBDBD; color: white;")
        btn_sell.clicked.connect(self._on_sell)
        dispose_layout.addWidget(btn_sell)

        btn_planet = QPushButton("送入喵星")
        btn_planet.setStyleSheet("background-color: #CE93D8; color: white;")
        btn_planet.clicked.connect(self._on_send_to_planet)
        self._btn_planet = btn_planet
        dispose_layout.addWidget(btn_planet)

        layout.addLayout(dispose_layout)

        # 关闭按钮
        btn_close = QPushButton("关闭")
        btn_close.setStyleSheet("background-color: #E0D0C0; color: #5D4037;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignmentFlag.AlignCenter)

    def _refresh(self) -> None:
        """刷新模态窗口内容"""
        cat = self._get_cat()
        if cat is None:
            self.accept()
            return

        # 头部信息
        breeds = load_cat_breeds()
        breed = get_breed_by_id(breeds, cat.breed_id)
        color = breed.base_color if breed else "#888888"

        # 更新图片或颜色块
        pixmap = None
        if breed:
            pixmap = load_cat_image(breed, cat.maturity_stage.value, (80, 80))

        if pixmap:
            self._color_label.setPixmap(pixmap)
            self._color_label.setStyleSheet("border-radius: 12px;")
        else:
            self._color_label.clear()
            self._color_label.setStyleSheet(f"background-color: {color}; border-radius: 12px;")

        self._name_edit.setText(cat.name)
        self._star_display.set_stars(cat.star_rating)
        self._stage_label.setText(f"阶段: {cat.maturity_stage.value}")

        # 属性条
        self._hunger_bar.set_value(cat.hunger)
        self._mood_bar.set_value(cat.mood)
        self._health_bar.set_value(cat.health)

        # 星级经验条
        from meow.constants import STAR_THRESHOLDS
        current_star = cat.star_rating
        if current_star < 5:
            exp_in_level = cat.star_exp - STAR_THRESHOLDS[current_star - 1]
            exp_needed = STAR_THRESHOLDS[current_star] - STAR_THRESHOLDS[current_star - 1]
            self._exp_bar.set_value(exp_in_level)
            self._exp_bar._max_value = exp_needed
        else:
            self._exp_bar.set_value(100)
            self._exp_bar._max_value = 100

        # 刷新物品下拉框
        self._item_combo.clear()
        if self.engine.player:
            for slot in self.engine.player.inventory:
                item = get_item_by_id(self.engine.item_catalog, slot.item_id)
                if item:
                    self._item_combo.addItem(
                        f"{item.name} x{slot.quantity} ({item.category.value})",
                        item.item_id,
                    )

        # 喵星按钮状态
        self._btn_planet.setEnabled(cat.is_eligible_for_planet)

    def _on_name_changed(self) -> None:
        """猫咪重命名"""
        cat = self._get_cat()
        if cat:
            new_name = self._name_edit.text().strip()
            if new_name:
                old_name = cat.name
                cat.name = new_name
                logger.info(f"猫咪重命名: '{old_name}' -> '{new_name}'")

    def _on_feed(self) -> None:
        """喂食"""
        item_id = self._item_combo.currentData()
        if item_id:
            self.engine.feed_cat(self.cat_id, item_id)
            self._refresh()

    def _on_play(self) -> None:
        """玩耍"""
        item_id = self._item_combo.currentData()
        if item_id:
            self.engine.play_cat(self.cat_id, item_id)
            self._refresh()

    def _on_pet(self) -> None:
        """抚摸（无消耗）"""
        self.engine.pet_cat(self.cat_id)
        self._refresh()

    def _on_heal(self) -> None:
        """救护"""
        item_id = self._item_combo.currentData()
        if item_id:
            self.engine.heal_cat(self.cat_id, item_id)
            self._refresh()

    def _on_sell(self) -> None:
        """卖出猫咪（二次确认）"""
        cat = self._get_cat()
        if not cat:
            return
        from meow.systems.economy import EconomySystem
        price = EconomySystem.calculate_cat_sell_price(cat)
        reply = QMessageBox.question(
            self, "确认卖出",
            f"确定要卖出 '{cat.name}'（{cat.star_rating}★）吗？\n将获得 {price} 金币。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.engine.sell_cat(self.cat_id)
            self.accept()

    def _on_send_to_planet(self) -> None:
        """送入喵星（二次确认）"""
        cat = self._get_cat()
        if not cat:
            return
        reply = QMessageBox.question(
            self, "确认送入喵星",
            f"确定要将 '{cat.name}' 送入喵星吗？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.engine.send_to_planet(self.cat_id)
            self.accept()
