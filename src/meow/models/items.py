"""物品与品种数据模型

定义物品目录（ItemDef）、猫咪品种目录（CatBreedDef）和仓库格子（InventorySlot）。
这些是纯数据类，不包含游戏逻辑。
"""

from dataclasses import dataclass, field

from meow.constants import ItemCategory


@dataclass
class ItemDef:
    """物品定义（来自目录数据，非实例）

    每个物品对应一种食物、玩具或药品，定义其效果和购买条件。
    """
    item_id: str            # 唯一标识，如 "food_basic"
    name: str               # 显示名称
    category: ItemCategory  # 分类：食物/玩具/药品
    description: str        # 描述文本
    buy_price: int          # 商店购买价格（金币）
    effect_stat: str        # 影响的属性："hunger" / "mood" / "health"
    effect_value: float     # 效果数值（恢复量）
    unlock_level: int       # 解锁所需玩家等级
    image_path: str = ""    # 图标资源路径（可选）


@dataclass
class CatBreedDef:
    """猫咪品种定义（来自目录数据）

    每个品种定义了外观、价格和解锁条件。
    """
    breed_id: str           # 唯一标识，如 "tabby"
    name: str               # 品种名称
    description: str        # 品种简介（现实世界品种介绍）
    buy_price: int          # 购买幼崽价格（金币）
    unlock_level: int       # 解锁所需玩家等级
    base_color: str         # 无图片时的回退颜色（十六进制），如 "#D2691E"
    image_paths: dict = field(default_factory=dict)  # 成熟阶段 → 图片路径映射


@dataclass
class InventorySlot:
    """仓库格子：持有物品的堆叠

    物品以堆叠形式存储，同一物品可叠加，堆叠无上限。
    数量归零时应从仓库列表中移除。
    """
    item_id: str   # 对应 ItemDef 的 item_id
    quantity: int  # 持有数量

    def add(self, qty: int = 1) -> None:
        """增加物品数量"""
        self.quantity += qty

    def remove(self, qty: int = 1) -> bool:
        """移除物品数量，成功返回 True，数量不足返回 False"""
        if self.quantity < qty:
            return False
        self.quantity -= qty
        return True

    def to_dict(self) -> dict:
        return {"item_id": self.item_id, "quantity": self.quantity}

    @classmethod
    def from_dict(cls, data: dict) -> "InventorySlot":
        return cls(item_id=data["item_id"], quantity=data["quantity"])
