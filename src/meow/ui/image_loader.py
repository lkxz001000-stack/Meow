"""图片加载与缓存工具

提供统一的图片加载接口，支持按路径加载 QPixmap 并缓存，
避免重复磁盘 IO。当图片文件不存在时返回 None，UI 层可据此回退到色块/emoji。
"""

import logging
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from meow.models.items import CatBreedDef, ItemDef

logger = logging.getLogger(__name__)

# 图片根目录
IMAGE_DIR = Path(__file__).parent.parent / "assets" / "images"

# 缓存：(相对路径, 宽, 高) → QPixmap
_cache: dict[tuple[str, int, int], QPixmap] = {}


def load_image(path: str, size: tuple[int, int]) -> QPixmap | None:
    """加载图片并缓存

    Args:
        path: 相对于 assets/images/ 的路径，如 "cats/tabby_mature.png"
        size: (宽, 高)，图片会被缩放到此尺寸

    Returns:
        QPixmap 或 None（文件不存在时）
    """
    if not path:
        return None

    w, h = size
    cache_key = (path, w, h)

    if cache_key in _cache:
        return _cache[cache_key]

    file_path = IMAGE_DIR / path
    if not file_path.exists():
        return None

    pixmap = QPixmap(str(file_path))
    if pixmap.isNull():
        logger.warning(f"图片加载失败: {file_path}")
        return None

    scaled = pixmap.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation)
    _cache[cache_key] = scaled
    return scaled


def load_cat_image(breed: CatBreedDef, maturity_stage: str, size: tuple[int, int]) -> QPixmap | None:
    """加载猫咪品种图片，按成熟阶段查找，回退到其他阶段

    Args:
        breed: 品种定义
        maturity_stage: 当前成熟阶段 ("baby"/"growth"/"mature"/"elder")
        size: (宽, 高)
    """
    if not breed.image_paths:
        return None

    # 优先使用当前阶段
    stage_order = [maturity_stage, "mature", "growth", "baby", "elder"]
    for stage in stage_order:
        path = breed.image_paths.get(stage)
        if path:
            img = load_image(path, size)
            if img:
                return img

    return None


def load_item_image(item: ItemDef, size: tuple[int, int]) -> QPixmap | None:
    """加载物品图标

    Args:
        item: 物品定义
        size: (宽, 高)
    """
    if not item.image_path:
        return None
    return load_image(item.image_path, size)
