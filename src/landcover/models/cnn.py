"""Baseline CNN for EuroSAT-MS patch classification."""

from dataclasses import asdict, dataclass

import torch
from torch import nn

from ..data.pipeline import load_project_config


@dataclass
class CNNConfig:
    in_channels: int
    num_classes: int
    conv_channels: tuple = (32, 64, 128)
    hidden_dim: int = 128
    dropout: float = 0.3

    def to_dict(self):
        data = asdict(self)
        data["conv_channels"] = list(self.conv_channels)
        return data

    @classmethod
    def from_dict(cls, data):
        data = dict(data)
        data["conv_channels"] = tuple(data["conv_channels"])
        return cls(**data)


def cnn_config_from_project(**overrides):
    """Read input channels and class count from configs/project.json."""
    project = load_project_config()
    values = {
        "in_channels": project["image_shape"][0],
        "num_classes": len(project["classes"]),
    }
    values.update(overrides)
    return CNNConfig(**values)


def _conv_block(in_channels, out_channels):
    return nn.Sequential(
        nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1),
        nn.BatchNorm2d(out_channels),
        nn.ReLU(inplace=True),
        nn.MaxPool2d(2),
    )


class BaselineCNN(nn.Module):
    """Input (N, 13, 64, 64) -> logits (N, 10). No softmax here."""

    def __init__(self, config):
        super().__init__()
        self.config = config
        blocks = []
        previous = config.in_channels
        for channels in config.conv_channels:
            blocks.append(_conv_block(previous, channels))
            previous = channels
        self.features = nn.Sequential(*blocks)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(previous, config.hidden_dim),
            nn.ReLU(inplace=True),
            nn.Dropout(config.dropout),
            nn.Linear(config.hidden_dim, config.num_classes),
        )

    def forward(self, x):
        return self.classifier(self.pool(self.features(x)))


def build_model(config=None):
    if config is None:
        config = cnn_config_from_project()
    return BaselineCNN(config)