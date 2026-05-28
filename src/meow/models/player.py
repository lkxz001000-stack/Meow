"""玩家管理类

Player 管理玩家等级、经验值、金币、猫咪集合和仓库。
负责升级判定、金币收支、仓库操作和猫咪栏位管理。
"""

import logging
from dataclasses import dataclass, field
from typing import Optional

from meow.constants import (
    INITIAL_GOLD,
    INITIAL_CAT_SLOTS,
    INITIAL_INVENTORY_SLOTS,
    PLAYER_MAX_LEVEL,
    PLAYER_BASE_EXP,
    PLAYER_EXP_SCALE,
    CAT_PLANET_BONUS_PER_CAT,
    CAT_PLANET_MAX_CATS,
)
from meow.models.cat import Cat
from meow.models.items import InventorySlot

logger = logging.getLogger(__name__)


def exp_required_for_level(level: int) -> float:
    """计算从 level 升到 level+1 所需的经验值

    公式：PLAYER_BASE_EXP × level × (1 + PLAYER_EXP_SCALE × level)
    例：1→2 需要 115, 9→10 需要 2115
    """
    return PLAYER_BASE_EXP * level * (1 + PLAYER_EXP_SCALE * level)


@dataclass
class Player:
    """玩家实体

    管理玩家的成长数据、经济资产和猫咪集合。
    """
    name: str = "Player"
    level: int = 1
    exp: float = 0.0
    gold: int = INITIAL_GOLD
    cat_slots: int = INITIAL_CAT_SLOTS
    inventory_slots: int = INITIAL_INVENTORY_SLOTS
    cats: list[Cat] = field(default_factory=list)
    inventory: list[InventorySlot] = field(default_factory=list)
    codex_unlocked: set[str] = field(default_factory=set)  # 已解锁的图鉴 ID 集合
    cats_sent_to_planet: int = 0  # 已送入喵星的猫咪数量
    log_entries: list[str] = field(default_factory=list)  # 游戏内日志

    # ----------------------------------------------------------
    # 只读属性
    # ----------------------------------------------------------

    @property
    def planet_bonus(self) -> float:
        """喵星金币加成倍率

        每送入一只 5★ 猫咪，全局金币产出 +0.25%。
        返回值为乘法因子，如 0.025 表示 +2.5%。
        """
        count = min(self.cats_sent_to_planet, CAT_PLANET_MAX_CATS)
        return count * CAT_PLANET_BONUS_PER_CAT

    @property
    def exp_to_next_level(self) -> float:
        """升到下一级所需的经验值，已满级时返回 0"""
        if self.level >= PLAYER_MAX_LEVEL:
            return 0.0
        return exp_required_for_level(self.level)

    @property
    def living_cats(self) -> list[Cat]:
        """获取所有存活的猫咪"""
        return [c for c in self.cats if c.is_alive]

    # ----------------------------------------------------------
    # 经验与等级
    # ----------------------------------------------------------

    def add_exp(self, amount: float) -> Optional[int]:
        """增加玩家经验值，返回升级后的新等级（未升级返回 None）

        升级逻辑：经验超过阈值时自动升级，溢出经验结转。
        """
        if self.level >= PLAYER_MAX_LEVEL:
            return None

        self.exp += amount
        new_level = None

        # 循环处理可能的连续升级
        while self.level < PLAYER_MAX_LEVEL:
            required = exp_required_for_level(self.level)
            if self.exp >= required:
                self.exp -= required
                self.level += 1
                new_level = self.level
                logger.info(f"玩家升级！当前等级: {self.level}")
            else:
                break

        return new_level

    # ----------------------------------------------------------
    # 金币管理
    # ----------------------------------------------------------

    def add_gold(self, amount: int) -> None:
        """增加金币"""
        self.gold += amount

    def spend_gold(self, amount: int) -> bool:
        """消费金币，余额不足返回 False"""
        if self.gold < amount:
            logger.debug(f"金币不足: 需要 {amount}，当前 {self.gold}")
            return False
        self.gold -= amount
        return True

    # ----------------------------------------------------------
    # 仓库管理
    # ----------------------------------------------------------

    def add_to_inventory(self, item_id: str, qty: int = 1) -> bool:
        """将物品加入仓库

        如果已有同类型物品则叠加，否则使用空格子。
        仓库已满时返回 False。
        """
        # 尝试叠加到已有堆叠
        for slot in self.inventory:
            if slot.item_id == item_id:
                slot.add(qty)
                logger.debug(f"仓库叠加: {item_id} x{qty}，当前 {slot.quantity}")
                return True

        # 检查是否有空格子
        if len(self.inventory) >= self.inventory_slots:
            logger.debug("仓库已满，无法添加物品")
            return False

        # 创建新堆叠
        self.inventory.append(InventorySlot(item_id=item_id, quantity=qty))
        logger.debug(f"仓库新增: {item_id} x{qty}")
        return True

    def remove_from_inventory(self, item_id: str, qty: int = 1) -> bool:
        """从仓库移除物品，成功返回 True，数量不足返回 False"""
        for slot in self.inventory:
            if slot.item_id == item_id:
                if slot.remove(qty):
                    # 数量归零时移除该格子
                    if slot.quantity <= 0:
                        self.inventory.remove(slot)
                    logger.debug(f"仓库移除: {item_id} x{qty}")
                    return True
                return False
        return False

    def get_inventory_count(self, item_id: str) -> int:
        """获取指定物品的持有数量"""
        for slot in self.inventory:
            if slot.item_id == item_id:
                return slot.quantity
        return 0

    # ----------------------------------------------------------
    # 猫咪管理
    # ----------------------------------------------------------

    def get_cat(self, cat_id: str) -> Optional[Cat]:
        """根据 ID 获取猫咪"""
        for cat in self.cats:
            if cat.cat_id == cat_id:
                return cat
        return None

    def add_cat(self, cat: Cat) -> bool:
        """添加猫咪到栏位，栏位已满返回 False"""
        if len(self.living_cats) >= self.cat_slots:
            logger.debug("养猫栏位已满")
            return False
        self.cats.append(cat)
        # 猫咪入栏时解锁品种图鉴
        self.codex_unlocked.add(cat.breed_id)
        logger.info(f"猫咪 '{cat.name}' (品种: {cat.breed_id}) 已加入栏位")
        return True

    def remove_cat(self, cat_id: str) -> Optional[Cat]:
        """移除猫咪（卖出或送入喵星），返回被移除的猫咪"""
        cat = self.get_cat(cat_id)
        if cat:
            self.cats.remove(cat)
            logger.info(f"猫咪 '{cat.name}' 已从栏位移除")
        return cat

    # ----------------------------------------------------------
    # 日志
    # ----------------------------------------------------------

    def add_log(self, message: str) -> None:
        """添加一条游戏内日志"""
        self.log_entries.append(message)
        # 限制日志条数，保留最近 500 条
        if len(self.log_entries) > 500:
            self.log_entries = self.log_entries[-500:]

    # ----------------------------------------------------------
    # 序列化
    # ----------------------------------------------------------

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "name": self.name,
            "level": self.level,
            "exp": self.exp,
            "gold": self.gold,
            "cat_slots": self.cat_slots,
            "inventory_slots": self.inventory_slots,
            "cats": [c.to_dict() for c in self.cats],
            "inventory": [s.to_dict() for s in self.inventory],
            "codex_unlocked": list(self.codex_unlocked),
            "cats_sent_to_planet": self.cats_sent_to_planet,
            "log_entries": self.log_entries[-200:],  # 存档只保留最近 200 条
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Player":
        """从字典反序列化"""
        player = cls(
            name=data.get("name", "Player"),
            level=data.get("level", 1),
            exp=data.get("exp", 0.0),
            gold=data.get("gold", INITIAL_GOLD),
            cat_slots=data.get("cat_slots", INITIAL_CAT_SLOTS),
            inventory_slots=data.get("inventory_slots", INITIAL_INVENTORY_SLOTS),
            cats=[Cat.from_dict(c) for c in data.get("cats", [])],
            inventory=[InventorySlot.from_dict(s) for s in data.get("inventory", [])],
            codex_unlocked=set(data.get("codex_unlocked", [])),
            cats_sent_to_planet=data.get("cats_sent_to_planet", 0),
            log_entries=data.get("log_entries", []),
        )
        return player
