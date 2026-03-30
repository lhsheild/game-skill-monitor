"""训练数据模型"""

from dataclasses import dataclass, field
from typing import Dict, List, Any
import numpy as np

from .detection import BoundingBox


@dataclass
class TrainingSample:
    """训练样本"""

    image: np.ndarray
    label: str
    bbox: BoundingBox
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrainingData:
    """训练数据集"""

    samples: List[TrainingSample] = field(default_factory=list)
