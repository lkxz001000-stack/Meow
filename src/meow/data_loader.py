"""数据加载器

启动时从 assets/data/ 目录加载物品和品种的 JSON 目录数据，
解析为对应的 dataclass 对象供游戏系统使用。
"""

import json
import logging
from pathlib import Path
from typing import Optional

from meow.constants import ItemCategory
from meow.models.items import ItemDef, CatBreedDef

logger = logging.getLogger(__name__)

# 数据文件所在目录
DATA_DIR = Path(__file__).parent / "assets" / "data"


def load_items() -> list[ItemDef]:
    """从 items.json 加载物品目录

    返回 ItemDef 列表，每个元素代表一种可购买的物品。
    """
    filepath = DATA_DIR / "items.json"
    if not filepath.exists():
        logger.warning(f"物品数据文件不存在: {filepath}")
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    items = []
    for entry in raw_data:
        try:
            item = ItemDef(
                item_id=entry["item_id"],
                name=entry["name"],
                category=ItemCategory(entry["category"]),
                description=entry["description"],
                buy_price=entry["buy_price"],
                effect_stat=entry["effect_stat"],
                effect_value=entry["effect_value"],
                unlock_level=entry["unlock_level"],
                image_path=entry.get("image_path", ""),
            )
            items.append(item)
        except (KeyError, ValueError) as e:
            logger.error(f"解析物品数据失败: {entry} - {e}")

    logger.info(f"已加载 {len(items)} 种物品")
    return items


def load_cat_breeds() -> list[CatBreedDef]:
    """从 cat_breeds.json 加载猫咪品种目录

    返回 CatBreedDef 列表，每个元素代表一种可购买的猫咪品种。
    """
    filepath = DATA_DIR / "cat_breeds.json"
    if not filepath.exists():
        logger.warning(f"品种数据文件不存在: {filepath}")
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    breeds = []
    for entry in raw_data:
        try:
            breed = CatBreedDef(
                breed_id=entry["breed_id"],
                name=entry["name"],
                description=entry["description"],
                buy_price=entry["buy_price"],
                unlock_level=entry["unlock_level"],
                base_color=entry.get("base_color", "#888888"),
                image_paths=entry.get("image_paths", {}),
            )
            breeds.append(breed)
        except (KeyError, ValueError) as e:
            logger.error(f"解析品种数据失败: {entry} - {e}")

    # logger.info(f"已加载 {len(breeds)} 种猫咪品种")
    return breeds


def get_item_by_id(items: list[ItemDef], item_id: str) -> Optional[ItemDef]:
    """根据 item_id 查找物品定义"""
    for item in items:
        if item.item_id == item_id:
            return item
    return None


def get_breed_by_id(breeds: list[CatBreedDef], breed_id: str) -> Optional[CatBreedDef]:
    """根据 breed_id 查找品种定义"""
    for breed in breeds:
        if breed.breed_id == breed_id:
            return breed
    return None
