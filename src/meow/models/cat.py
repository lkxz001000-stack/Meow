"""猫咪实体类

Cat 是游戏的核心实体，封装了所有属性、状态机和行为方法。
属性值范围 0-100，每次修改后自动钳位。
"""

import logging
import uuid
from dataclasses import dataclass

from meow.constants import (
    CAT_INITIAL_HEALTH,
    CAT_INITIAL_HUNGER,
    CAT_INITIAL_MOOD,
    HUNGER_DECAY_PER_TICK,
    MOOD_DECAY_PER_TICK,
    HEALTH_DECAY_PER_TICK,
    HEALTH_DECAY_THRESHOLD,
    STAR_EXP_MIN_HEALTH,
    STAR_EXP_MIN_MOOD,
    STAR_EXP_PER_TICK,
    STAR_THRESHOLDS,
    MaturityStage,
    MATURITY_THRESHOLDS,
    ACTION_FEED_HUNGER,
    ACTION_PLAY_MOOD,
    ACTION_PET_MOOD,
    ACTION_HEAL_HEALTH,
    GOLD_BASE_PER_TICK,
    CAT_PLANET_BONUS_PER_CAT,
    CAT_BASE_SELL_PRICE,
)

logger = logging.getLogger(__name__)


def _clamp(value: float, min_val: float = 0.0, max_val: float = 100.0) -> float:
    """将数值钳位到 [min_val, max_val] 范围"""
    return max(min_val, min(max_val, value))


@dataclass
class Cat:
    """猫咪实体

    属性说明：
    - hunger/mood/health: 核心属性，0-100 量表，随时间衰减
    - star_exp: 累计星级经验，仅在健康值>=60且心情值>=60时累积
    - total_care_seconds: 累计饲养时长（秒），用于判定成熟阶段
    - is_alive: 存活状态，健康值归零时变为 False
    """

    cat_id: str         # UUID 唯一标识
    breed_id: str       # 品种 ID（对应 CatBreedDef）
    name: str           # 猫咪名字（可修改）
    hunger: float = CAT_INITIAL_HUNGER
    mood: float = CAT_INITIAL_MOOD
    health: float = CAT_INITIAL_HEALTH
    star_exp: float = 0.0
    total_care_seconds: float = 0.0
    is_alive: bool = True

    @classmethod
    def create(cls, breed_id: str, name: str) -> "Cat":
        """创建一只新猫咪，分配 UUID"""
        return cls(cat_id=str(uuid.uuid4()), breed_id=breed_id, name=name)

    # ----------------------------------------------------------
    # 只读属性
    # ----------------------------------------------------------

    @property
    def star_rating(self) -> int:
        """当前星级（1-5），基于累计 star_exp 判定"""
        rating = 1
        for i, threshold in enumerate(STAR_THRESHOLDS):
            if self.star_exp >= threshold:
                rating = i + 1
        return rating

    @property
    def maturity_stage(self) -> MaturityStage:
        """当前成熟阶段，基于总饲养时长判定"""
        stage = MaturityStage.BABY
        for s, threshold in sorted(MATURITY_THRESHOLDS.items(), key=lambda x: x[1], reverse=True):
            if self.total_care_seconds >= threshold:
                stage = s
                break
        return stage

    @property
    def is_eligible_for_planet(self) -> bool:
        """是否可送入喵星（需达到 5★ 且存活）"""
        return self.is_alive and self.star_rating >= 5

    @property
    def gold_per_tick(self) -> float:
        """每 tick 的基础金币产出（未含喵星加成）

        公式：GOLD_BASE_PER_TICK × 星级 × (健康+心情)/200
        只有健康值>=60 且心情值>=60 时才产出金币。
        """
        if not self.is_alive:
            return 0.0
        if self.health < STAR_EXP_MIN_HEALTH or self.mood < STAR_EXP_MIN_MOOD:
            return 0.0
        state_factor = (self.health + self.mood) / 200.0
        return GOLD_BASE_PER_TICK * self.star_rating * state_factor

    # ----------------------------------------------------------
    # 核心 tick 逻辑（每秒调用一次）
    # ----------------------------------------------------------

    def tick(self, delta_seconds: float) -> None:
        """推进一个时间步，更新所有属性

        步骤：
        1. 饱食度自然衰减
        2. 心情值自然衰减
        3. 当饱食度和心情值同时低于阈值时，健康值衰减
        4. 健康值归零时猫咪死亡
        5. 累加饲养时长
        6. 满足条件时累积星级经验
        """
        if not self.is_alive:
            return

        # 步骤 1: 饱食度衰减
        self.hunger = _clamp(self.hunger - HUNGER_DECAY_PER_TICK * delta_seconds)

        # 步骤 2: 心情值衰减
        self.mood = _clamp(self.mood - MOOD_DECAY_PER_TICK * delta_seconds)

        # 步骤 3: 健康值条件衰减（饱食度和心情值同时过低时触发）
        if self.hunger < HEALTH_DECAY_THRESHOLD and self.mood < HEALTH_DECAY_THRESHOLD:
            self.health = _clamp(self.health - HEALTH_DECAY_PER_TICK * delta_seconds)

        # 步骤 4: 死亡判定
        if self.health <= 0:
            self.health = 0.0
            self.is_alive = False
            logger.info(f"猫咪 '{self.name}' (ID: {self.cat_id}) 因健康耗尽不幸离世")
            return

        # 步骤 5: 累加饲养时长
        self.total_care_seconds += delta_seconds

        # 步骤 6: 星级经验累积（健康值和心情值均达标时）
        if self.health >= STAR_EXP_MIN_HEALTH and self.mood >= STAR_EXP_MIN_MOOD:
            self.star_exp += STAR_EXP_PER_TICK * delta_seconds

    # ----------------------------------------------------------
    # 互动行为
    # ----------------------------------------------------------

    def feed(self, amount: float = ACTION_FEED_HUNGER) -> None:
        """喂食：恢复饱食度"""
        if not self.is_alive:
            return
        old = self.hunger
        self.hunger = _clamp(self.hunger + amount)
        logger.debug(f"猫咪 '{self.name}' 喂食: 饱食度 {old:.1f} -> {self.hunger:.1f}")

    def play(self, amount: float = ACTION_PLAY_MOOD) -> None:
        """玩耍：恢复心情值"""
        if not self.is_alive:
            return
        old = self.mood
        self.mood = _clamp(self.mood + amount)
        logger.debug(f"猫咪 '{self.name}' 玩耍: 心情值 {old:.1f} -> {self.mood:.1f}")

    def pet(self, amount: float = ACTION_PET_MOOD) -> None:
        """抚摸：小幅恢复心情值（无消耗）"""
        if not self.is_alive:
            return
        old = self.mood
        self.mood = _clamp(self.mood + amount)
        logger.debug(f"猫咪 '{self.name}' 抚摸: 心情值 {old:.1f} -> {self.mood:.1f}")

    def heal(self, amount: float = ACTION_HEAL_HEALTH) -> None:
        """救护：恢复健康值"""
        if not self.is_alive:
            return
        old = self.health
        self.health = _clamp(self.health + amount)
        logger.debug(f"猫咪 '{self.name}' 救护: 健康值 {old:.1f} -> {self.health:.1f}")

    # ----------------------------------------------------------
    # 序列化
    # ----------------------------------------------------------

    def to_dict(self) -> dict:
        """序列化为字典"""
        return {
            "cat_id": self.cat_id,
            "breed_id": self.breed_id,
            "name": self.name,
            "hunger": self.hunger,
            "mood": self.mood,
            "health": self.health,
            "star_exp": self.star_exp,
            "total_care_seconds": self.total_care_seconds,
            "is_alive": self.is_alive,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cat":
        """从字典反序列化"""
        return cls(
            cat_id=data["cat_id"],
            breed_id=data["breed_id"],
            name=data["name"],
            hunger=data.get("hunger", CAT_INITIAL_HUNGER),
            mood=data.get("mood", CAT_INITIAL_MOOD),
            health=data.get("health", CAT_INITIAL_HEALTH),
            star_exp=data.get("star_exp", 0.0),
            total_care_seconds=data.get("total_care_seconds", 0.0),
            is_alive=data.get("is_alive", True),
        )
