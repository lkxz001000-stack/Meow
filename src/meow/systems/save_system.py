"""存档系统

负责游戏数据的 JSON 序列化与反序列化。
存档文件位于项目根目录的 save/ 文件夹。
"""

import json
import logging
from pathlib import Path
from typing import Optional

from meow.models.player import Player

logger = logging.getLogger(__name__)

# 存档目录：项目根目录下的 save/
SAVE_DIR = Path(__file__).parent.parent.parent.parent / "save"
SAVE_FILE = SAVE_DIR / "meow_save.json"

# 存档格式版本号，用于未来数据迁移
SAVE_VERSION = 1


class SaveSystem:
    """存档管理器

    提供保存、加载、检测和删除存档的静态方法。
    所有 I/O 操作都在此模块完成，游戏逻辑不直接操作文件。
    """

    @staticmethod
    def ensure_save_dir() -> None:
        """确保存档目录存在，不存在则自动创建"""
        SAVE_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def save(player: Player, game_meta: Optional[dict] = None) -> None:
        """将游戏状态保存为 JSON 文件

        Args:
            player: 玩家对象（包含所有猫咪和仓库数据）
            game_meta: 额外的游戏元数据（如版本信息）
        """
        SaveSystem.ensure_save_dir()

        data = {
            "version": SAVE_VERSION,
            "player": player.to_dict(),
            "meta": game_meta or {},
        }

        try:
            SAVE_FILE.write_text(
                json.dumps(data, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            logger.info(f"存档成功: {SAVE_FILE}")
        except Exception as e:
            logger.error(f"存档失败: {e}")

    @staticmethod
    def load() -> Optional[tuple[Player, dict]]:
        """从 JSON 文件加载游戏状态

        Returns:
            (Player, meta) 元组，无存档时返回 None
        """
        if not SAVE_FILE.exists():
            logger.info("未找到存档文件")
            return None

        try:
            raw = SAVE_FILE.read_text(encoding="utf-8")
            data = json.loads(raw)
            version = data.get("version", 1)

            # 未来可在此处添加版本迁移逻辑
            if version != SAVE_VERSION:
                logger.warning(f"存档版本不匹配: 文件版本 {version}，当前版本 {SAVE_VERSION}")

            player = Player.from_dict(data["player"])
            meta = data.get("meta", {})
            logger.info(f"存档加载成功: 玩家 '{player.name}'，等级 {player.level}，金币 {player.gold}")
            return player, meta
        except Exception as e:
            logger.error(f"存档加载失败: {e}")
            return None

    @staticmethod
    def has_save() -> bool:
        """检测是否存在存档文件"""
        return SAVE_FILE.exists()

    @staticmethod
    def delete_save() -> None:
        """删除存档文件"""
        if SAVE_FILE.exists():
            SAVE_FILE.unlink()
            logger.info("存档已删除")
