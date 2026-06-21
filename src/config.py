from dataclasses import dataclass


@dataclass(frozen=True)
class ModelConfig:
    image_size: int = 224
    batch_size: int = 32
    epochs: int = 10
    learning_rate: float = 1e-4
    validation_split: float = 0.2


@dataclass(frozen=True)
class InferenceConfig:
    positive_threshold: float = 0.7
    smooth_window: int = 5
