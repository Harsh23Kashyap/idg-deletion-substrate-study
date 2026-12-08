"""Development-slice baseline: IG vs IDG deletion AUC (zero substrate) on rank-0 image per class."""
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


def main(out_dir):
    out_dir = os.path.join(PKG, out_dir)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    if integrity.sha256_file(L.WEIGHTS) != L.WEIGHTS_SHA256:
        sys.exit("weights sha256 mismatch")
    model = L.load_model()
    images = L.select_images(model, ranks=[0])
    progress = os.path.join(out_dir, "progress.jsonl")
    rows = []
    with integrity.open_new(os.path.join(out_dir, "per_image.jsonl")) as f:
        for im in images:
            x = L.load_image(os.path.join(L.VAL_DIR, im["wnid"], im["file"]))
            row = dict(im)
            for method in ("IG", "IDG"):
                t0 = time.time()
                sal = L.attribution(method, x, model, im["label"])
                t1 = time.time()
                row[f"del_zero_{method}"] = L.auc(L.deletion_curve(model, x, sal, "zero"))
                row[f"sec_attr_{method}"] = round(t1 - t0, 2)
                row[f"sec_del_{method}"] = round(time.time() - t1, 2)
            row["early_rise_0.2"] = L.early_rise_fraction(model, x, im["label"])
            f.write(json.dumps(row) + "\n")
            f.flush()
            integrity.append_progress(progress, {"file": im["file"], "t": time.time()})
            rows.append(row)
    ig = np.array([r["del_zero_IG"] for r in rows])
    idg = np.array([r["del_zero_IDG"] for r in rows])
    d = ig - idg
    summary = {
        "n": len(rows), "mean_IG": float(ig.mean()), "mean_IDG": float(idg.mean()),
        "mean_diff_IG_minus_IDG": float(d.mean()), "sd_diff": float(d.std(ddof=1)),
        "idg_lower_count": int((d > 0).sum()), "bootstrap95_diff": L.paired_bootstrap_ci(d),
        "median_early_rise_0.2": float(np.median([r["early_rise_0.2"] for r in rows])),
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline")
