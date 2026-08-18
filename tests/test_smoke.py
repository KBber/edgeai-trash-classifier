"""Smoke tests for `src/models/mobilenet_pytorch.py`.

These tests do NOT require any of the trained weights; they verify that:
1. the model object can be instantiated;
2. a forward pass on random data produces the expected output shape;
3. the model parameter count is consistent.
"""

import sys
from pathlib import Path

import pytest
import torch

# Make src/ importable when running `pytest tests/` from the repo root.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from models.mobilenet_pytorch import create_mobilenet  # noqa: E402


@pytest.mark.parametrize("num_classes", [2, 245, 1000])
def test_forward_shape(num_classes):
    model = create_mobilenet(num_classes=num_classes)
    model.eval()
    with torch.no_grad():
        x = torch.randn(2, 3, 224, 224)
        y = model(x)
    assert y.shape == (2, num_classes), f"got {y.shape}, want (2, {num_classes})"


def test_model_is_in_eval_no_dropout_active():
    """At eval() the dropout layers should be no-ops."""
    model = create_mobilenet(num_classes=245)
    model.eval()
    x = torch.randn(4, 3, 224, 224)
    out1 = model(x)
    out2 = model(x)
    # because model is deterministic at eval, both should be identical
    assert torch.allclose(out1, out2)


def test_param_count_sanity():
    """MobileNetV2-ImageNet should have ~2.2 M params, plus our 245-class
    head should add a few hundred K params."""
    model = create_mobilenet(num_classes=245)
    n = sum(p.numel() for p in model.parameters())
    # we expect roughly 2.2 M + 0.5 M head = 2.7 M
    assert 2_000_000 < n < 5_000_000, f"unexpected param count: {n}"
