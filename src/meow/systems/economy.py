"""经济系统

负责金币产出计算、猫咪卖出价格和栏位解锁价格。
所有公式集中在本模块，方便平衡性调整。
"""

import logging

from meow.constants import (
    GOLD_BASE_PER_TICK,
    CAT_PLANET_BONUS_PER_CAT,
    CAT_PLANET_MAX_CATS,
    CAT_BASE_SELL_PRICE,
    STAR_EXP_MIN_HEALTH,
    STAR_EXP_MIN_MOOD,
    CAT_SLOT_COSTS,
    MAX_CAT_SLOTS,
    SLOT_EXPANSION_COST_BASE,
    SLOT_EXPANSION_COST_SCALE,
)
from meow.models.cat import Cat

logger = logging.getLogger(__name__)


class EconomySystem:
    """经济系统计算器

    提供各种金币相关计算的静态方法。
    """

    @staticmethod
    def calculate_gold_for_cat(cat: Cat, planet_bonus: float) -> float:
        """计算单只猫每 tick 产生的金币

        公式：GOLD_BASE_PER_TICK × 星级 × (健康+心情)/200 × (1 + 喵星加成)
        前提：健康值 >= 60 且心情值 >= 60

        Args:
            cat: 猫咪对象
            planet_bonus: 喵星加成倍率（如 0.025 表示 +2.5%）
        """
        if not cat.is_alive:
            return 0.0
        if cat.health < STAR_EXP_MIN_HEALTH or cat.mood < STAR_EXP_MIN_MOOD:
            return 0.0

        state_factor = (cat.health + cat.mood) / 200.0
        gold = GOLD_BASE_PER_TICK * cat.star_rating * state_factor * (1 + planet_bonus)
        return gold

    @staticmethod
    def calculate_cat_sell_price(cat: Cat) -> int:
        """计算猫咪卖出价格

        公式：CAT_BASE_SELL_PRICE × 星级
        """
        return CAT_BASE_SELL_PRICE * cat.star_rating

    @staticmethod
    def calculate_slot_cost(current_slots: int) -> int:
        """计算解锁下一个养猫栏位的费用

        从 CAT_SLOT_COSTS 字典中查找，超出字典范围则使用递增公式。
        """
        next_slots = current_slots + 1
        if next_slots in CAT_SLOT_COSTS:
            return CAT_SLOT_COSTS[next_slots]
        # 超出预设范围时使用指数递增
        base = CAT_SLOT_COSTS.get(max(CAT_SLOT_COSTS.keys()), 4000)
        return int(base * 1.5 ** (next_slots - max(CAT_SLOT_COSTS.keys())))

    @staticmethod
    def calculate_inventory_expansion_cost(current_slots: int) -> int:
        """计算仓库扩容费用

        公式：SLOT_EXPANSION_COST_BASE × SLOT_EXPANSION_COST_SCALE ^ (当前格子数 - 初始格子数)
        """
        from meow.constants import INITIAL_INVENTORY_SLOTS
        expansions = current_slots - INITIAL_INVENTORY_SLOTS
        return int(SLOT_EXPANSION_COST_BASE * (SLOT_EXPANSION_COST_SCALE ** expansions))

    @staticmethod
    def can_buy_slot(current_slots: int) -> bool:
        """检查是否还能购买更多栏位"""
        return current_slots < MAX_CAT_SLOTS
