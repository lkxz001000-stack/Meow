"""商店面板

分类展示可购买的商品：
- 猫咪：按玩家等级逐步解锁的品种幼崽
- 道具：食物、玩具、药品
- 扩容：养猫栏位、仓库格子
"""

import logging

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QPushButton, QGridLayout, QSpinBox, QMessageBox, QInputDialog,
)
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.data_loader import get_item_by_id, get_breed_by_id
from meow.models.items import ItemDef, CatBreedDef
from meow.ui.image_loader import load_cat_image, load_item_image
from meow.constants import ItemCategory

logger = logging.getLogger(__name__)


class ShopPanel(QDialog):
    """商店面板"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("商店")
        self.setMinimumSize(500, 450)
        self.setStyleSheet("""
            QDialog { background-color: #FFF8F0; }
            QTabWidget::pane { border: 1px solid #E0D0C0; border-radius: 8px; background: #FFF; }
            QTabBar::tab {
                background: #F5E6D3; padding: 8px 20px; margin-right: 2px;
                border-top-left-radius: 8px; border-top-right-radius: 8px;
                font-size: 13px;
            }
            QTabBar::tab:selected { background: #FFF; font-weight: bold; }
        """)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # 金币显示
        self._gold_label = QLabel(f"当前金币: {self.engine.player.gold if self.engine.player else 0}")
        self._gold_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F57F17;")
        layout.addWidget(self._gold_label)

        tabs = QTabWidget()
        tabs.addTab(self._create_cats_tab(), "猫咪")
        tabs.addTab(self._create_items_tab(), "道具")
        tabs.addTab(self._create_expansion_tab(), "扩容")
        layout.addWidget(tabs)

    def _create_cats_tab(self) -> QWidget:
        """猫咪购买标签页"""
        widget = QWidget()
        layout = QGridLayout(widget)
        layout.setSpacing(10)

        breeds = self.engine.get_breed_catalog_for_level()
        for i, breed in enumerate(breeds):
            card = self._create_breed_card(breed)
            layout.addWidget(card, i // 2, i % 2)

        if not breeds:
            label = QLabel("暂无可购买的猫咪品种\n提升等级解锁更多！")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("color: #999; font-size: 14px;")
            layout.addWidget(label)

        return widget

    def _create_items_tab(self) -> QWidget:
        """道具购买标签页"""
        widget = QWidget()
        layout = QGridLayout(widget)
        layout.setSpacing(10)

        items = self.engine.get_item_catalog_for_level()
        for i, item in enumerate(items):
            card = self._create_item_card(item)
            layout.addWidget(card, i // 2, i % 2)

        if not items:
            label = QLabel("暂无可购买的道具\n提升等级解锁更多！")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("color: #999; font-size: 14px;")
            layout.addWidget(label)

        return widget

    def _create_expansion_tab(self) -> QWidget:
        """扩容标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(16)

        player = self.engine.player
        if player is None:
            return widget

        # 养猫栏位扩容
        from meow.systems.economy import EconomySystem
        if EconomySystem.can_buy_slot(player.cat_slots):
            slot_cost = EconomySystem.calculate_slot_cost(player.cat_slots)
            slot_row = QHBoxLayout()
            slot_row.addWidget(QLabel(f"养猫栏位: {player.cat_slots} 个"))
            slot_row.addStretch()
            btn_slot = QPushButton(f"解锁 ({slot_cost} 金币)")
            btn_slot.setStyleSheet("background-color: #E88D67; color: white; border-radius: 8px; padding: 8px 16px;")
            btn_slot.clicked.connect(lambda: self._buy_slot())
            slot_row.addWidget(btn_slot)
            layout.addLayout(slot_row)
        else:
            layout.addWidget(QLabel("养猫栏位已达上限"))

        # 仓库扩容
        inv_cost = EconomySystem.calculate_inventory_expansion_cost(player.inventory_slots)
        inv_row = QHBoxLayout()
        inv_row.addWidget(QLabel(f"仓库格子: {player.inventory_slots} 个"))
        inv_row.addStretch()
        btn_inv = QPushButton(f"扩容+5 ({inv_cost} 金币)")
        btn_inv.setStyleSheet("background-color: #81C784; color: white; border-radius: 8px; padding: 8px 16px;")
        btn_inv.clicked.connect(lambda: self._buy_inv_expansion())
        inv_row.addWidget(btn_inv)
        layout.addLayout(inv_row)

        layout.addStretch()
        return widget

    def _create_breed_card(self, breed: CatBreedDef) -> QWidget:
        """创建品种购买卡片"""
        card = QWidget()
        card.setFixedSize(220, 140)
        card.setStyleSheet("""
            QWidget {
                background: #FFF; border: 1px solid #E0D0C0; border-radius: 10px;
            }
        """)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 8, 12, 8)

        # 品种图片
        img_label = QLabel()
        img_label.setFixedSize(50, 50)
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pixmap = load_cat_image(breed, "baby", (50, 50))
        if pixmap:
            img_label.setPixmap(pixmap)
        else:
            img_label.setStyleSheet(f"background-color: {breed.base_color}; border-radius: 8px;")
        layout.addWidget(img_label)

        # 右侧文字和按钮
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)

        name_label = QLabel(f"{breed.name}")
        name_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        text_layout.addWidget(name_label)

        desc_label = QLabel(breed.description[:30] + "..." if len(breed.description) > 30 else breed.description)
        desc_label.setStyleSheet("font-size: 11px; color: #888;")
        text_layout.addWidget(desc_label)

        btn = QPushButton(f"购买 ({breed.buy_price} 金币)")
        btn.setStyleSheet("background-color: #E88D67; color: white; border-radius: 6px; padding: 6px;")
        btn.clicked.connect(lambda checked, b=breed: self._buy_cat(b))
        text_layout.addWidget(btn)

        layout.addLayout(text_layout)

        return card

    def _create_item_card(self, item: ItemDef) -> QWidget:
        """创建道具购买卡片"""
        card = QWidget()
        card.setFixedSize(220, 120)
        card.setStyleSheet("""
            QWidget {
                background: #FFF; border: 1px solid #E0D0C0; border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 8, 12, 8)

        # 物品图片或 emoji 图标
        item_pixmap = load_item_image(item, (32, 32))
        if item_pixmap:
            icon_label = QLabel()
            icon_label.setPixmap(item_pixmap)
            icon_label.setFixedSize(32, 32)
            name_row = QHBoxLayout()
            name_row.addWidget(icon_label)
            name_label = QLabel(item.name)
            name_label.setStyleSheet("font-size: 14px; font-weight: bold;")
            name_row.addWidget(name_label)
            name_row.addStretch()
            layout.addLayout(name_row)
        else:
            cat_icons = {"food": "🍽️", "toy": "🎾", "medicine": "💊"}
            icon = cat_icons.get(item.category.value, "📦")
            name_label = QLabel(f"{icon} {item.name}")
            name_label.setStyleSheet("font-size: 14px; font-weight: bold;")
            layout.addWidget(name_label)

        effect_label = QLabel(f"{item.effect_stat} +{item.effect_value:.0f}")
        effect_label.setStyleSheet("font-size: 11px; color: #4CAF50;")
        layout.addWidget(effect_label)

        btn = QPushButton(f"购买 ({item.buy_price} 金币)")
        btn.setStyleSheet("background-color: #81C784; color: white; border-radius: 6px; padding: 6px;")
        btn.clicked.connect(lambda checked, i=item: self._buy_item(i))
        layout.addWidget(btn)

        return card

    def _buy_cat(self, breed: CatBreedDef) -> None:
        """购买猫咪幼崽"""
        name, ok = QInputDialog.getText(self, "给猫咪取名", f"为你的新 {breed.name} 取个名字：", text=breed.name)
        if ok and name.strip():
            self.engine.buy_cat(breed.breed_id, name.strip())
            self._refresh_gold()

    def _buy_item(self, item: ItemDef) -> None:
        """购买道具"""
        self.engine.buy_item(item.item_id)
        self._refresh_gold()

    def _buy_slot(self) -> None:
        """购买栏位"""
        self.engine.buy_slot()
        self._refresh_gold()

    def _buy_inv_expansion(self) -> None:
        """购买仓库扩容"""
        self.engine.buy_inventory_expansion()
        self._refresh_gold()

    def _refresh_gold(self) -> None:
        if self.engine.player:
            self._gold_label.setText(f"当前金币: {self.engine.player.gold}")
