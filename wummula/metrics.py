"""Evaluation metrics (pure functions, no dependencies)."""
from __future__ import annotations

from dataclasses import dataclass

POSITIVE = "crisis"
NEGATIVE = "not_crisis"
LABELS = (POSITIVE, NEGATIVE)


@dataclass(frozen=True)
class BinaryMetrics:
    tp: int
    fp: int
    fn: int
    tn: int

    @property
    def n(self) -> int:
        return self.tp + self.fp + self.fn + self.tn

    @property
    def precision(self) -> float | None:
        d = self.tp + self.fp
        return self.tp / d if d else None

    @property
    def recall(self) -> float | None:
        d = self.tp + self.fn
        return self.tp / d if d else None

    @property
    def f1(self) -> float | None:
        p, r = self.precision, self.recall
        if p is None or r is None or (p + r) == 0:
            return None if (p is None or r is None) else 0.0
        return 2 * p * r / (p + r)


def binary_metrics(y_true: list[str], y_pred: list[str]) -> BinaryMetrics:
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    for v in (*y_true, *y_pred):
        if v not in LABELS:
            raise ValueError(f"label must be one of {LABELS}, got {v!r}")
    tp = sum(t == POSITIVE and p == POSITIVE for t, p in zip(y_true, y_pred))
    fp = sum(t == NEGATIVE and p == POSITIVE for t, p in zip(y_true, y_pred))
    fn = sum(t == POSITIVE and p == NEGATIVE for t, p in zip(y_true, y_pred))
    tn = sum(t == NEGATIVE and p == NEGATIVE for t, p in zip(y_true, y_pred))
    return BinaryMetrics(tp, fp, fn, tn)


def top_k_accuracy(expected: list[str], retrieved: list[list[str]], k: int) -> float | None:
    if len(expected) != len(retrieved):
        raise ValueError("expected and retrieved must have the same length")
    if not expected:
        return None
    return sum(e in r[:k] for e, r in zip(expected, retrieved)) / len(expected)


def fmt(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.3f}"
