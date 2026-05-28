"""图鉴面板

分页展示猫咪图鉴和物品图鉴（玩具、食物、药品）。
已解锁条目显示详情，未解锁显示剪影。
"""

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTabWidget, QWidget, QLabel, QGridLayout, QScrollArea,
)
from PySide6.QtCore import Qt

from meow.systems.engine import GameEngine
from meow.data_loader import load_items, load_cat_breeds
from meow.ui.image_loader import load_cat_image, load_item_image
from meow.constants import ItemCategory


class CodexPanel(QDialog):
    """图鉴面板"""

    def __init__(self, engine: GameEngine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.setWindowTitle("图鉴")
        self.setMinimumSize(500, 450)
        self.setStyleSheet("""
            QDialog { background-color: #FFF8F0; }
            QTabWidget::pane { border: 1px solid #E0D0C0; border-radius: 8px; background: #FFF; }
            QTabBar::tab {
                background: #F5E6D3; padding: 8px 16px; margin-right: 2px;
                border-top-left-radius: 8px; border-top-right-radius: 8px; font-size: 13px;
            }
            QTabBar::tab:selected { background: #FFF; font-weight: bold; }
        """)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        tabs.addTab(self._create_cat_codex(), "猫猫")
        tabs.addTab(self._create_item_codex(ItemCategory.TOY), "玩具")
        tabs.addTab(self._create_item_codex(ItemCategory.FOOD), "食物")
        tabs.addTab(self._create_item_codex(ItemCategory.MEDICINE), "药品")
        layout.addWidget(tabs)

    def _create_cat_codex(self) -> QWidget:
        """猫咪图鉴标签页"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        grid = QGridLayout(container)
        grid.setSpacing(10)

        breeds = load_cat_breeds()
        unlocked = self.engine.player.codex_unlocked if self.engine.player else set()

        for i, breed in enumerate(breeds):
            card = QWidget()
            card.setFixedSize(140, 160)
            is_unlocked = breed.breed_id in unlocked

            if is_unlocked:
                card.setStyleSheet("""
                    QWidget { background: #FFF; border: 1px solid #E0D0C0; border-radius: 10px; }
                """)
            else:
                card.setStyleSheet("""
                    QWidget { background: #EEE; border: 1px solid #DDD; border-radius: 10px; }
                """)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)

            if is_unlocked:
                # 品种图片或颜色块
                img_label = QLabel()
                img_label.setFixedSize(60, 60)
                img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                pixmap = load_cat_image(breed, "mature", (60, 60))
                if pixmap:
                    img_label.setPixmap(pixmap)
                else:
                    img_label.setStyleSheet(f"background-color: {breed.base_color}; border-radius: 10px;")
                card_layout.addWidget(img_label, alignment=Qt.AlignmentFlag.AlignCenter)

                name = QLabel(breed.name)
                name.setStyleSheet("font-size: 13px; font-weight: bold;")
                name.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(name)

                desc = QLabel(breed.description[:25] + "...")
                desc.setStyleSheet("font-size: 10px; color: #888;")
                desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
                desc.setWordWrap(True)
                card_layout.addWidget(desc)
            else:
                q = QLabel("?")
                q.setStyleSheet("font-size: 32px; color: #CCC;")
                q.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(q)

                name = QLabel("???")
                name.setStyleSheet("font-size: 13px; color: #AAA;")
                name.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(name)

            grid.addWidget(card, i // 3, i % 3)

        scroll.setWidget(container)
        return scroll

    def _create_item_codex(self, category: ItemCategory) -> QWidget:
        """物品图鉴标签页"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        grid = QGridLayout(container)
        grid.setSpacing(10)

        items = [i for i in load_items() if i.category == category]
        unlocked = self.engine.player.codex_unlocked if self.engine.player else set()

        for i, item in enumerate(items):
            card = QWidget()
            card.setFixedSize(140, 120)
            is_unlocked = item.item_id in unlocked

            if is_unlocked:
                card.setStyleSheet("QWidget { background: #FFF; border: 1px solid #E0D0C0; border-radius: 10px; }")
            else:
                card.setStyleSheet("QWidget { background: #EEE; border: 1px solid #DDD; border-radius: 10px; }")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 8, 8, 8)

            if is_unlocked:
                # 物品图片
                img_label = QLabel()
                img_label.setFixedSize(40, 40)
                img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                item_pixmap = load_item_image(item, (40, 40))
                if item_pixmap:
                    img_label.setPixmap(item_pixmap)
                else:
                    img_label.setText(item.name[0] if item.name else "?")
                    img_label.setStyleSheet("font-size: 20px; color: #E88D67; background: #FFF3E0; border-radius: 8px;")
                card_layout.addWidget(img_label, alignment=Qt.AlignmentFlag.AlignCenter)

                name = QLabel(item.name)
                name.setStyleSheet("font-size: 13px; font-weight: bold;")
                name.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(name)

                desc = QLabel(item.description[:20] + "...")
                desc.setStyleSheet("font-size: 10px; color: #888;")
                desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
                desc.setWordWrap(True)
                card_layout.addWidget(desc)

                effect = QLabel(f"{item.effect_stat} +{item.effect_value:.0f}")
                effect.setStyleSheet("font-size: 11px; color: #4CAF50;")
                effect.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(effect)
            else:
                q = QLabel("?")
                q.setStyleSheet("font-size: 28px; color: #CCC;")
                q.setAlignment(Qt.AlignmentFlag.AlignCenter)
                card_layout.addWidget(q)

            grid.addWidget(card, i // 3, i % 3)

        scroll.setWidget(container)
        return scroll
