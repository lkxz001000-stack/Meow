"""游戏引擎

GameEngine 是游戏的核心控制器，拥有 QTimer 主循环，
协调 Player、Cat、EconomySystem 和 SaveSystem 之间的交互。
UI 层通过 Qt 信号接收状态更新，不直接修改游戏状态。
"""

import logging
from datetime import datetime
from typing import Optional

from PySide6.QtCore import QObject, QTimer, Signal

from meow.constants import (
    TICK_INTERVAL_MS,
    AUTO_SAVE_INTERVAL,
    PLAYER_EXP_PER_TICK,
    STAR_EXP_MIN_HEALTH,
    STAR_EXP_MIN_MOOD,
    CAT_PLANET_MAX_CATS,
    INITIAL_GOLD,
    INITIAL_CAT_SLOTS,
)
from meow.models.cat import Cat
from meow.models.player import Player
from meow.models.items import ItemDef, CatBreedDef
from meow.systems.economy import EconomySystem
from meow.systems.save_system import SaveSystem
from meow.data_loader import load_items, load_cat_breeds, get_item_by_id, get_breed_by_id

logger = logging.getLogger(__name__)


class GameEngine(QObject):
    """游戏引擎

    信号：
    - tick_completed: 每次 tick 完成后发射，UI 刷新用
    - cat_died(cat_id): 猫咪死亡时发射
    - level_up(new_level): 玩家升级时发射
    - gold_changed(new_gold): 金币变动时发射
    - log_message(message): 记录游戏事件
    - error_message(message): 错误提示
    """

    tick_completed = Signal()
    cat_died = Signal(str)
    level_up = Signal(int)
    gold_changed = Signal(int)
    log_message = Signal(str)
    error_message = Signal(str)

    def __init__(self):
        super().__init__()
        self.player: Optional[Player] = None

        # 加载目录数据
        self.item_catalog: list[ItemDef] = load_items()
        self.breed_catalog: list[CatBreedDef] = load_cat_breeds()

        # 主循环定时器
        self._timer = QTimer(self)
        self._timer.setInterval(TICK_INTERVAL_MS)
        self._timer.timeout.connect(self._on_tick)

        # 自动存档计数器
        self._tick_count: int = 0

    # ----------------------------------------------------------
    # 游戏生命周期
    # ----------------------------------------------------------

    def new_game(self, player_name: str) -> None:
        """开始新游戏"""
        self.player = Player(name=player_name, gold=INITIAL_GOLD, cat_slots=INITIAL_CAT_SLOTS)
        self._tick_count = 0
        msg = f"新游戏开始！玩家: {player_name}"
        logger.info(msg)
        self._emit_log(msg)

    def load_game(self) -> bool:
        """加载存档，成功返回 True"""
        result = SaveSystem.load()
        if result is None:
            self.error_message.emit("未找到存档文件")
            return False

        self.player, meta = result
        self._tick_count = 0
        msg = f"存档加载成功！玩家: {self.player.name}，等级: {self.player.level}"
        logger.info(msg)
        self._emit_log(msg)
        return True

    def start(self) -> None:
        """启动游戏主循环"""
        if self.player is None:
            logger.error("无法启动：玩家数据未初始化")
            return
        self._timer.start()
        logger.info("游戏主循环已启动")

    def pause(self) -> None:
        """暂停游戏主循环"""
        self._timer.stop()
        logger.info("游戏主循环已暂停")

    def save_game(self) -> None:
        """保存当前游戏状态"""
        if self.player is None:
            return
        SaveSystem.save(self.player)
        self._emit_log("游戏已保存")

    # ----------------------------------------------------------
    # 猫咪互动动作
    # ----------------------------------------------------------

    def feed_cat(self, cat_id: str, item_id: str) -> bool:
        """喂食猫咪

        从仓库消耗一个食物道具，恢复猫咪饱食度。
        成功返回 True，道具不足或猫咪异常返回 False。
        """
        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        item = get_item_by_id(self.item_catalog, item_id)
        if item is None or item.effect_stat != "hunger":
            self.error_message.emit("该物品不是食物")
            return False

        if not self.player.remove_from_inventory(item_id):
            self.error_message.emit("仓库中没有该物品")
            return False

        cat.feed(item.effect_value)
        self.player.codex_unlocked.add(item_id)
        self._emit_log(f"给 '{cat.name}' 喂食了 {item.name}")
        self.tick_completed.emit()
        return True

    def play_cat(self, cat_id: str, item_id: str) -> bool:
        """与猫咪玩耍

        从仓库消耗一个玩具，恢复猫咪心情值。
        """
        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        item = get_item_by_id(self.item_catalog, item_id)
        if item is None or item.effect_stat != "mood":
            self.error_message.emit("该物品不是玩具")
            return False

        if not self.player.remove_from_inventory(item_id):
            self.error_message.emit("仓库中没有该物品")
            return False

        cat.play(item.effect_value)
        self.player.codex_unlocked.add(item_id)
        self._emit_log(f"用 {item.name} 陪 '{cat.name}' 玩耍")
        self.tick_completed.emit()
        return True

    def pet_cat(self, cat_id: str) -> bool:
        """抚摸猫咪（无消耗）"""
        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        cat.pet()
        self._emit_log(f"抚摸了 '{cat.name}'")
        self.tick_completed.emit()
        return True

    def heal_cat(self, cat_id: str, item_id: str) -> bool:
        """救护猫咪

        从仓库消耗一个药品，恢复猫咪健康值。
        """
        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        item = get_item_by_id(self.item_catalog, item_id)
        if item is None or item.effect_stat != "health":
            self.error_message.emit("该物品不是药品")
            return False

        if not self.player.remove_from_inventory(item_id):
            self.error_message.emit("仓库中没有该物品")
            return False

        cat.heal(item.effect_value)
        self.player.codex_unlocked.add(item_id)
        self._emit_log(f"用 {item.name} 救治了 '{cat.name}'")
        self.tick_completed.emit()
        return True

    # ----------------------------------------------------------
    # 商店动作
    # ----------------------------------------------------------

    def buy_item(self, item_id: str, qty: int = 1) -> bool:
        """从商店购买物品"""
        if self.player is None:
            return False

        item = get_item_by_id(self.item_catalog, item_id)
        if item is None:
            self.error_message.emit("物品不存在")
            return False

        if self.player.level < item.unlock_level:
            self.error_message.emit(f"需要等级 {item.unlock_level} 才能购买")
            return False

        total_cost = item.buy_price * qty
        if not self.player.spend_gold(total_cost):
            self.error_message.emit("金币不足")
            return False

        if not self.player.add_to_inventory(item_id, qty):
            # 仓库满，退还金币
            self.player.add_gold(total_cost)
            self.error_message.emit("仓库已满")
            return False

        self.player.codex_unlocked.add(item_id)
        self._emit_log(f"购买了 {item.name} x{qty}，花费 {total_cost} 金币")
        self.gold_changed.emit(self.player.gold)
        self.tick_completed.emit()
        return True

    def buy_cat(self, breed_id: str, cat_name: str) -> bool:
        """从商店购买猫咪幼崽"""
        if self.player is None:
            return False

        breed = get_breed_by_id(self.breed_catalog, breed_id)
        if breed is None:
            self.error_message.emit("品种不存在")
            return False

        if self.player.level < breed.unlock_level:
            self.error_message.emit(f"需要等级 {breed.unlock_level} 才能购买")
            return False

        if not self.player.spend_gold(breed.buy_price):
            self.error_message.emit("金币不足")
            return False

        new_cat = Cat.create(breed_id=breed_id, name=cat_name)
        if not self.player.add_cat(new_cat):
            # 栏位已满，退还金币
            self.player.add_gold(breed.buy_price)
            self.error_message.emit("养猫栏位已满")
            return False

        self._emit_log(f"购买了一只 {breed.name} 幼崽，取名 '{cat_name}'，花费 {breed.buy_price} 金币")
        self.gold_changed.emit(self.player.gold)
        self.tick_completed.emit()
        return True

    def buy_slot(self) -> bool:
        """购买一个养猫栏位"""
        if self.player is None:
            return False

        if not EconomySystem.can_buy_slot(self.player.cat_slots):
            self.error_message.emit("已达最大栏位数")
            return False

        cost = EconomySystem.calculate_slot_cost(self.player.cat_slots)
        if not self.player.spend_gold(cost):
            self.error_message.emit("金币不足")
            return False

        self.player.cat_slots += 1
        self._emit_log(f"解锁了新的养猫栏位（共 {self.player.cat_slots} 个），花费 {cost} 金币")
        self.gold_changed.emit(self.player.gold)
        self.tick_completed.emit()
        return True

    def buy_inventory_expansion(self) -> bool:
        """购买仓库扩容"""
        if self.player is None:
            return False

        cost = EconomySystem.calculate_inventory_expansion_cost(self.player.inventory_slots)
        if not self.player.spend_gold(cost):
            self.error_message.emit("金币不足")
            return False

        self.player.inventory_slots += 5  # 每次扩容增加 5 格
        self._emit_log(f"仓库扩容至 {self.player.inventory_slots} 格，花费 {cost} 金币")
        self.gold_changed.emit(self.player.gold)
        self.tick_completed.emit()
        return True

    # ----------------------------------------------------------
    # 猫咪处置
    # ----------------------------------------------------------

    def sell_cat(self, cat_id: str) -> bool:
        """卖出猫咪"""
        if self.player is None:
            return False

        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        price = EconomySystem.calculate_cat_sell_price(cat)
        self.player.remove_cat(cat_id)
        self.player.add_gold(price)
        self._emit_log(f"卖出了 '{cat.name}'（{cat.star_rating}★），获得 {price} 金币")
        self.gold_changed.emit(self.player.gold)
        self.tick_completed.emit()
        return True

    def send_to_planet(self, cat_id: str) -> bool:
        """将 5★ 猫咪送入喵星"""
        if self.player is None:
            return False

        cat = self._get_cat(cat_id)
        if cat is None:
            return False

        if not cat.is_eligible_for_planet:
            self.error_message.emit("只有 5★ 猫咪才能送入喵星")
            return False

        if self.player.cats_sent_to_planet >= CAT_PLANET_MAX_CATS:
            self.error_message.emit("喵星已满（最多 100 只）")
            return False

        self.player.remove_cat(cat_id)
        self.player.cats_sent_to_planet += 1
        bonus_pct = self.player.planet_bonus * 100
        self._emit_log(f"'{cat.name}' 已送入喵星！当前喵星加成: +{bonus_pct:.2f}%")
        self.tick_completed.emit()
        return True

    # ----------------------------------------------------------
    # 主循环
    # ----------------------------------------------------------

    def _on_tick(self) -> None:
        """每秒调用一次，推进游戏状态

        步骤：
        1. 对每只存活的猫咪执行 tick（属性衰减）
        2. 计算金币产出并累加
        3. 计算玩家经验并检查升级
        4. 检测猫咪死亡
        5. 自动存档
        6. 发射 tick_completed 信号
        """
        if self.player is None:
            return

        delta = TICK_INTERVAL_MS / 1000.0  # 转换为秒

        # 步骤 1-4: 遍历所有猫咪
        for cat in self.player.living_cats:
            # 记录死亡前的状态
            was_alive = cat.is_alive

            # 步骤 1: 属性衰减
            cat.tick(delta)

            # 步骤 2: 金币产出（基于衰减后的状态）
            gold = EconomySystem.calculate_gold_for_cat(cat, self.player.planet_bonus)
            if gold > 0:
                self.player.add_gold(int(gold))

            # 步骤 3: 玩家经验产出（猫咪健康且快乐时）
            if cat.is_alive and cat.health >= STAR_EXP_MIN_HEALTH and cat.mood >= STAR_EXP_MIN_MOOD:
                new_level = self.player.add_exp(PLAYER_EXP_PER_TICK * delta)
                if new_level is not None:
                    self.level_up.emit(new_level)
                    self._emit_log(f"玩家升级到 {new_level} 级！")

            # 步骤 4: 猫咪死亡检测
            if was_alive and not cat.is_alive:
                self.cat_died.emit(cat.cat_id)
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                death_msg = f"{timestamp} - 猫咪 '{cat.name}' 因健康耗尽不幸离世"
                self._emit_log(death_msg)

        # 步骤 5: 自动存档
        self._tick_count += 1
        if self._tick_count >= AUTO_SAVE_INTERVAL:
            self._tick_count = 0
            SaveSystem.save(self.player)

        # 步骤 6: 通知 UI 刷新
        self.tick_completed.emit()

    # ----------------------------------------------------------
    # 辅助方法
    # ----------------------------------------------------------

    def _get_cat(self, cat_id: str) -> Optional[Cat]:
        """获取猫咪，不存在或已死亡时返回 None"""
        if self.player is None:
            return None
        cat = self.player.get_cat(cat_id)
        if cat is None or not cat.is_alive:
            self.error_message.emit("猫咪不存在或已离世")
            return None
        return cat

    def _emit_log(self, message: str) -> None:
        """发射日志信号并记录到玩家日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] - {message}"
        self.log_message.emit(log_entry)
        if self.player:
            self.player.add_log(log_entry)
        logger.info(message)

    def get_item_catalog_for_level(self) -> list[ItemDef]:
        """获取当前玩家等级可购买的物品列表"""
        if self.player is None:
            return []
        return [i for i in self.item_catalog if i.unlock_level <= self.player.level]

    def get_breed_catalog_for_level(self) -> list[CatBreedDef]:
        """获取当前玩家等级可购买的品种列表"""
        if self.player is None:
            return []
        return [b for b in self.breed_catalog if b.unlock_level <= self.player.level]
