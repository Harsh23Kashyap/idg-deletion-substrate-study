"""Sealed evaluation runner: IG vs IDG deletion AUC under zero and blur substrates on ranks 1 to 7 per class."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.expanduser("../../toolkit"))

from prt import integrity  # noqa: E402
from src import idg_lib as L  # noqa: E402

RANKS = list(range(1, 8))
METHODS = ("IG", "IDG")
SUBSTRATES = ("zero", "blur")
MARGIN = 0.03


def analyse(rows):
    d_zero = np.array([r["del_zero_IG"] - r["del_zero_IDG"] for r in rows])
    d_blur = np.array([r["del_blur_IG"] - r["del_blur_IDG"] for r in rows])
    delta = d_zero - d_blur
    lo, hi = L.paired_bootstrap_ci(delta, seed=0)
    if lo > 0:
        verdict = "H1: advantage shrinks under blur"
    elif -MARGIN < lo and hi < MARGIN:
        verdict = "H0: substrate independent within margin"
    else:
        verdict = "inconclusive"
    rise = np.array([r["early_rise_0.2"] for r in rows])
    return {
        "n": len(rows),
        "primary_mean_delta": float(delta.mean()), "primary_ci95": [lo, hi], "verdict": verdict,
        "mean_D_zero": float(d_zero.mean()), "ci95_D_zero": L.paired_bootstrap_ci(d_zero, seed=1),
        "mean_D_blur": float(d_blur.mean()), "ci95_D_blur": L.paired_bootstrap_ci(d_blur, seed=2),
        "idg_lower_zero": int((d_zero > 0).sum()), "idg_lower_blur": int((d_blur > 0).sum()),
        "discordant_zero_vs_blur": int(((d_zero > 0) != (d_blur > 0)).sum()),
        "mechanism_share_rise_ge_0.8": float((rise >= 0.8).mean()),
        "means": {f"{s}_{m}": float(np.mean([r[f"del_{s}_{m}"] for r in rows])) for s in SUBSTRATES for m in METHODS},
    }


def main(out_dir):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, out_dir)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    if integrity.sha256_file(L.WEIGHTS) != L.WEIGHTS_SHA256:
        sys.exit("weights sha256 mismatch")
    model = L.load_model()
    images = L.select_images(model, ranks=RANKS)
    progress = os.path.join(out_dir, "progress.jsonl")
    rows = []
    with integrity.open_new(os.path.join(out_dir, "per_image.jsonl")) as f:
        for im in images:
            x = L.load_image(os.path.join(L.VAL_DIR, im["wnid"], im["file"]))
            row = dict(im)
            for m in METHODS:
                sal = L.attribution(m, x, model, im["label"])
                for s in SUBSTRATES:
                    row[f"del_{s}_{m}"] = L.auc(L.deletion_curve(model, x, sal, s))
            row["early_rise_0.2"] = L.early_rise_fraction(model, x, im["label"])
            f.write(json.dumps(row) + "\n")
            f.flush()
            integrity.append_progress(progress, {"file": im["file"], "t": time.time()})
            rows.append(row)
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(analyse(rows), f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/run-1")
