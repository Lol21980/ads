from __future__ import annotations


class TinyModel:
    """Small deterministic model used only by the isolated API tests."""

    def __init__(self, value: float = 1_234_567.0):
        self.value = float(value)

    def predict(self, frame):
        return [self.value for _ in range(len(frame))]
