import json
import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)

from src import idg_lib as L  # noqa: E402
from scripts import run_protocol as R  # noqa: E402

CLASS_INDEX = os.path.expanduser(
    "../../cache/code/Integrated-Decision-Gradients/util/class_maps/ImageNet/imagenet_class_index.json")


class Tiny(torch.nn.Module):
    """Linear 3-class model on a 3x224x224 input; class 0 reads only the first 224 pixels of channel 0."""

    def forward(self, x):
        s0 = x[:, 0].reshape(x.shape[0], -1)[:, :224].sum(1)
        return torch.stack([s0, torch.zeros_like(s0), torch.zeros_like(s0) - 1], 1)


def test_auc_trapezoid():
    assert L.auc(np.array([1.0, 1.0, 1.0])) == pytest.approx(1.0)
    assert L.auc(np.array([1.0, 0.0])) == pytest.approx(0.5)


@pytest.mark.skipif(not os.path.exists(CLASS_INDEX), reason="class index not cached")
def test_wnid_map_matches_imagenet_index():
    d = json.load(open(CLASS_INDEX))
    ref = {v[0]: int(k) for k, v in d.items()}
    for wnid, idx in L.WNID_TO_INDEX.items():
        assert ref[wnid] == idx


def test_deletion_removes_salient_pixels_first():
    x = torch.zeros(1, 3, 224, 224)
    x[0, 0, 0, :] = 1.0
    sal_good = np.zeros((224, 224))
    sal_good[0, :] = 1.0
    sal_bad = np.zeros((224, 224))
    sal_bad[-1, :] = 1.0
    good = L.auc(L.deletion_curve(Tiny(), x, sal_good, "zero"))
    bad = L.auc(L.deletion_curve(Tiny(), x, sal_bad, "zero"))
    assert good < bad


def test_blur_substrate_shape_and_constant_preserved():
    x = torch.ones(1, 3, 224, 224)
    b = L.substrate("blur", x)
    assert b.shape == x.shape
    assert float(b[0, :, 112, 112].mean()) == pytest.approx(1.0, abs=1e-5)


def test_bootstrap_ci_contains_mean():
    d = np.random.default_rng(3).normal(0.05, 0.1, 70)
    lo, hi = L.paired_bootstrap_ci(d)
    assert lo < d.mean() < hi


def test_analyse_verdicts():
    base = {"early_rise_0.2": 1.0}
    shrink = [dict(base, del_zero_IG=0.3, del_zero_IDG=0.1, del_blur_IG=0.2, del_blur_IDG=0.2) for _ in range(20)]
    assert R.analyse(shrink)["verdict"].startswith("H1")
    same = [dict(base, del_zero_IG=0.3, del_zero_IDG=0.1, del_blur_IG=0.3, del_blur_IDG=0.1) for _ in range(20)]
    assert R.analyse(same)["verdict"].startswith("H0")


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(R.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        R.main(str(tmp_path / "out"))


def test_runner_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(R.integrity, "check_seal", lambda pkg: [])
    existing = tmp_path / "out"
    existing.mkdir()
    with pytest.raises(SystemExit, match="refusing"):
        R.main(str(existing))
