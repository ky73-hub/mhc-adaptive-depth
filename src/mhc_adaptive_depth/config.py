"""Experiment configuration: dataclasses, YAML files and ``section.key=value`` overrides."""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .data import TaskConfig, seq_len, vocab_size
from .model import ModelConfig


@dataclass
class TrainConfig:
    stage: str = "backbone"  # "backbone" (full compute) | "router" (adapt gates on a trained backbone)
    steps: int = 2000
    batch_size: int = 128
    lr: float = 1e-3
    min_lr_ratio: float = 0.1
    warmup_steps: int = 100
    weight_decay: float = 0.1
    grad_clip: float = 1.0
    amp: bool = True  # fp16 autocast on GPU (RDNA2 has no fast bf16); ignored on CPU
    seed: int = 0
    device: str = "auto"
    train_hops: list = field(default_factory=lambda: [2, 3, 4, 5])
    # Per-hop auxiliary loss (training only): the i-th STEP position also predicts the entity reached
    # after i hops; cross-entropy averaged over each example's k STEP positions, times aux_weight.
    aux_weight: float = 0.0
    # Router stage
    compute_penalty: float = 0.0  # lambda * expected fraction of executed blocks
    gate_mode: str = "soft"  # "soft" | "ste" (hard forward, straight-through gradient)
    freeze_backbone: bool = False
    # Logging and periodic evaluation
    log_every: int = 50
    eval_every: int = 500
    eval_examples_per_hop: int = 256
    eval_seed: int = 1234


@dataclass
class ExperimentConfig:
    task: TaskConfig = field(default_factory=TaskConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    train: TrainConfig = field(default_factory=TrainConfig)


_SECTIONS = {"task": TaskConfig, "model": ModelConfig, "train": TrainConfig}


def _build(cls, data: dict):
    unknown = set(data) - {f.name for f in dataclasses.fields(cls)}
    if unknown:
        raise ValueError(f"unknown {cls.__name__} keys: {sorted(unknown)}")
    return cls(**data)


def config_from_dict(raw: dict) -> ExperimentConfig:
    unknown = set(raw) - set(_SECTIONS)
    if unknown:
        raise ValueError(f"unknown config sections: {sorted(unknown)}")
    cfg = ExperimentConfig(**{k: _build(cls, raw.get(k) or {}) for k, cls in _SECTIONS.items()})
    return finalize(cfg)


def finalize(cfg: ExperimentConfig) -> ExperimentConfig:
    """Fill in model fields that depend on the task."""
    cfg.model.vocab_size = vocab_size(cfg.task)
    cfg.model.max_seq_len = seq_len(cfg.task)
    if cfg.train.stage not in ("backbone", "router"):
        raise ValueError("train.stage must be 'backbone' or 'router'")
    if cfg.train.stage == "router":
        cfg.model.gated = True
    return cfg


def load_config(path: str | Path | None = None, overrides: list[str] | tuple = ()) -> ExperimentConfig:
    raw: dict = {k: {} for k in _SECTIONS}
    if path:
        loaded = yaml.safe_load(Path(path).read_text()) or {}
        for section, values in loaded.items():
            if section not in raw:
                raise ValueError(f"unknown config section {section!r}")
            raw[section].update(values or {})
    for ov in overrides:
        key, sep, value = ov.partition("=")
        section, _, name = key.partition(".")
        if not sep or section not in raw or not name:
            raise ValueError(f"override must look like section.key=value, got {ov!r}")
        raw[section][name] = yaml.safe_load(value)
    return config_from_dict(raw)


def config_to_dict(cfg: ExperimentConfig) -> dict:
    return dataclasses.asdict(cfg)
