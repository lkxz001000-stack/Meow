"""进度系统

管理玩家等级经验曲线和等级解锁逻辑。
"""

import logging

from meow.constants import PLAYER_MAX_LEVEL, PLAYER_BASE_EXP, PLAYER_EXP_SCALE
from meow.data_loader import load_items, load_cat_breeds

logger = logging.getLogger(__name__)


class ProgressionSystem:
    """进度系统计算器

    提供经验曲线计算和等级解锁查询。
    """

    @staticmethod
    def exp_required_for_level(level: int) -> float:
        """计算从 level 升到 level+1 所需的经验值

        公式：PLAYER_BASE_EXP × level × (1 + PLAYER_EXP_SCALE × level)
        """
        if level >= PLAYER_MAX_LEVEL:
            return 0.0
        return PLAYER_BASE_EXP * level * (1 + PLAYER_EXP_SCALE * level)

    @staticmethod
    def get_unlocked_items(player_level: int) -> list[str]:
        """获取指定玩家等级可购买的物品 ID 列表"""
        items = load_items()
        return [item.item_id for item in items if item.unlock_level <= player_level]

    @staticmethod
    def get_unlocked_breeds(player_level: int) -> list[str]:
        """获取指定玩家等级可购买的猫咪品种 ID 列表"""
        breeds = load_cat_breeds()
        return [breed.breed_id for breed in breeds if breed.unlock_level <= player_level]
