"""仓库面板

网格化展示持有的物品及数量，支持在面板内直接对猫咪使用物品。
"""

import logging

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGridLayout, QComboBox, QMessageBox,
)
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.data_loader import get_item_by_id
from meow.ui.image_loader import load_item_image
from meow.constants import ItemCategory

logger = logging.getLogger(__name__)


class InventoryPanel(QDialog):
    """仓库面板"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("仓库")
        self.setMinimumSize(450, 400)
        self.setStyleSheet("""
            QDialog { background-color: #FFF8F0; }
        """)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 仓库容量信息
        player = self.engine.player
        if player is None:
            return

        info = QLabel(f"仓库格子: {len(player.inventory)}/{player.inventory_slots}")
        info.setStyleSheet("font-size: 14px; font-weight: bold; color: #5D4037;")
        layout.addWidget(info)

        # 物品网格
        grid = QGridLayout()
        grid.setSpacing(8)

        for i, slot in enumerate(player.inventory):
            item = get_item_by_id(self.engine.item_catalog, slot.item_id)
            if item is None:
                continue

            card = QWidget()
            card.setFixedSize(130, 100)
            card.setStyleSheet("""
                QWidget {
                    background: #FFF; border: 1px solid #E0D0C0; border-radius: 10px;
                }
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 6, 8, 6)

            # 物品图片或 emoji 图标
            item_pixmap = load_item_image(item, (28, 28))
            if item_pixmap:
                icon_label = QLabel()
                icon_label.setPixmap(item_pixmap)
                icon_label.setFixedSize(28, 28)
                name_row = QHBoxLayout()
                name_row.addWidget(icon_label)
                name = QLabel(item.name)
                name.setStyleSheet("font-size: 12px; font-weight: bold;")
                name_row.addWidget(name)
                name_row.addStretch()
                card_layout.addLayout(name_row)
            else:
                cat_icons = {"food": "🍽️", "toy": "🎾", "medicine": "💊"}
                icon = cat_icons.get(item.category.value, "📦")
                name = QLabel(f"{icon} {item.name}")
                name.setStyleSheet("font-size: 12px; font-weight: bold;")
                card_layout.addWidget(name)

            qty = QLabel(f"x{slot.quantity}")
            qty.setStyleSheet("font-size: 14px; color: #E88D67; font-weight: bold;")
            card_layout.addWidget(qty)

            effect = QLabel(f"{item.effect_stat} +{item.effect_value:.0f}")
            effect.setStyleSheet("font-size: 10px; color: #4CAF50;")
            card_layout.addWidget(effect)

            grid.addWidget(card, i // 3, i % 3)

        layout.addLayout(grid)

        if not player.inventory:
            empty = QLabel("仓库是空的\n去商店购买一些道具吧！")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet("color: #999; font-size: 14px; padding: 40px;")
            layout.addWidget(empty)

        layout.addStretch()

        # 使用物品区域
        if player.inventory and player.living_cats:
            use_row = QHBoxLayout()
            use_row.addWidget(QLabel("使用物品:"))

            self._item_combo = QComboBox()
            for slot in player.inventory:
                item = get_item_by_id(self.engine.item_catalog, slot.item_id)
                if item:
                    self._item_combo.addItem(f"{item.name} x{slot.quantity}", item.item_id)
            use_row.addWidget(self._item_combo)

            use_row.addWidget(QLabel("给:"))

            self._cat_combo = QComboBox()
            for cat in player.living_cats:
                self._cat_combo.addItem(cat.name, cat.cat_id)
            use_row.addWidget(self._cat_combo)

            btn_use = QPushButton("使用")
            btn_use.setStyleSheet("background-color: #E88D67; color: white; border-radius: 6px; padding: 6px 16px;")
            btn_use.clicked.connect(self._use_item)
            use_row.addWidget(btn_use)

            layout.addLayout(use_row)

    def _use_item(self) -> None:
        """对指定猫咪使用物品"""
        item_id = self._item_combo.currentData()
        cat_id = self._cat_combo.currentData()
        if not item_id or not cat_id:
            return

        item = get_item_by_id(self.engine.item_catalog, item_id)
        if item is None:
            return

        # 根据物品类型调用对应的引擎方法
        if item.category == ItemCategory.FOOD:
            self.engine.feed_cat(cat_id, item_id)
        elif item.category == ItemCategory.TOY:
            self.engine.play_cat(cat_id, item_id)
        elif item.category == ItemCategory.MEDICINE:
            self.engine.heal_cat(cat_id, item_id)

        self.accept()
