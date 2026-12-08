"""Independent validator for the sealed extension run (results/run-2).

Built from PROTOCOL.md and the RISE deletion definition only; it reads raw JSONL outputs and
never imports package code. Writes results/extension-validation.json.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results/run-2")
VAL_DIR = os.path.expanduser("../../cache/datasets/imagenette2-320/imagenette2-320/val")
OUT = os.path.join(PKG, "results/extension-validation.json")

# ImageNet-1k class index of each Imagenette class (standard ILSVRC2012 ordering).
IMAGENET_INDEX = {
    "n01440764": 0, "n02102040": 217, "n02979186": 482, "n03000684": 491, "n03028079": 497,
    "n03394916": 566, "n03417042": 569, "n03425413": 571, "n03445777": 574, "n03888257": 701,
}
RANKS = list(range(1, 8))
FIELDS = [f"del_{s}_{m}" for s in ("zero", "blur") for m in ("IG", "IDG")]
MARGIN = 0.03
CI_TOL = 0.005  # bootstrap resampling scheme is not specified beyond count and seed
EXACT = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(s) for s in f if s.strip()]


def boot_ci(d, seed, n_boot=10000):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), size=(n_boot, len(d)))
    m = d[idx].mean(axis=1)
    return [float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


def recompute(rows):
    d_zero = np.array([r["del_zero_IG"] - r["del_zero_IDG"] for r in rows])
    d_blur = np.array([r["del_blur_IG"] - r["del_blur_IDG"] for r in rows])
    delta = d_zero - d_blur
    ci = boot_ci(delta, 0)
    if ci[0] > 0:
        verdict = "H1"
    elif -MARGIN < ci[0] and ci[1] < MARGIN:
        verdict = "H0"
    else:
        verdict = "inconclusive"
    return {
        "n": len(rows),
        "primary_mean_delta": float(delta.sum() / len(delta)),
        "primary_ci95": ci,
        "verdict": verdict,
        "mean_D_zero": float(d_zero.mean()), "ci95_D_zero": boot_ci(d_zero, 1),
        "mean_D_blur": float(d_blur.mean()), "ci95_D_blur": boot_ci(d_blur, 2),
        "idg_lower_zero": int(np.sum(d_zero > 0)), "idg_lower_blur": int(np.sum(d_blur > 0)),
        "discordant_zero_vs_blur": int(np.sum((d_zero > 0) ^ (d_blur > 0))),
        "mechanism_share_rise_ge_0.8": float(np.mean([r["early_rise_0.2"] >= 0.8 for r in rows])),
        "means": {k[4:]: float(np.mean([r[k] for r in rows])) for k in FIELDS},
    }


def check_rows(rows, progress, summary, dev_files):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("row count is 70", len(rows) == 70, f"{len(rows)} rows")
    files = [r["file"] for r in rows]
    add("file names unique", len(set(files)) == len(files), f"{len(set(files))} unique of {len(files)}")
    add("labels match ImageNet index of the wnid",
        all(IMAGENET_INDEX.get(r["wnid"]) == r["label"] for r in rows),
        f"{sum(IMAGENET_INDEX.get(r['wnid']) == r['label'] for r in rows)} of {len(rows)}")
    per_class = {w: sorted(r["rank"] for r in rows if r["wnid"] == w) for w in IMAGENET_INDEX}
    add("each of 10 classes has ranks 1 to 7", all(v == RANKS for v in per_class.values()),
        json.dumps({w: len(v) for w, v in per_class.items()}))
    add("no development slice image in the cohort", not (set(files) & dev_files),
        f"{len(set(files) & dev_files)} overlapping of {len(dev_files)} development images")
    on_disk = all(os.path.isfile(os.path.join(VAL_DIR, r["wnid"], r["file"])) for r in rows)
    add("every image exists in the Imagenette val split", on_disk)
    order_ok = True
    for w in IMAGENET_INDEX:
        cls = [r for r in rows if r["wnid"] == w]
        order_ok &= [r["rank"] for r in cls] == sorted(r["rank"] for r in cls)
        order_ok &= [r["file"] for r in cls] == sorted(r["file"] for r in cls)
    wn_seq = [r["wnid"] for r in rows]
    order_ok &= wn_seq == sorted(wn_seq)
    add("rows in class then sorted file-name order", order_ok)
    add("progress.jsonl lists the same files in the same order", [p["file"] for p in progress] == files,
        f"{len(progress)} progress rows")
    ts = [p["t"] for p in progress]
    add("progress timestamps increase", all(b > a for a, b in zip(ts, ts[1:])))
    vals = [r[k] for r in rows for k in FIELDS]
    add("every deletion AUC finite and in [0, 1]", all(math.isfinite(v) and 0 <= v <= 1 for v in vals),
        f"{len(vals)} values")
    add("early-rise share finite", all(math.isfinite(r["early_rise_0.2"]) for r in rows))

    rec = recompute(rows)
    for k in ("n", "idg_lower_zero", "idg_lower_blur", "discordant_zero_vs_blur"):
        add(f"count {k} matches summary", rec[k] == summary.get(k), f"recomputed {rec[k]}, reported {summary.get(k)}")
    for k in ("primary_mean_delta", "mean_D_zero", "mean_D_blur", "mechanism_share_rise_ge_0.8"):
        add(f"{k} matches summary", abs(rec[k] - summary.get(k, float("nan"))) <= EXACT,
            f"recomputed {rec[k]:.12f}, reported {summary.get(k)}")
    for k, v in rec["means"].items():
        add(f"mean AUC {k} matches summary", abs(v - summary["means"].get(k, float("nan"))) <= EXACT, f"{v:.12f}")
    for k in ("primary_ci95", "ci95_D_zero", "ci95_D_blur"):
        diff = max(abs(a - b) for a, b in zip(rec[k], summary.get(k, [float("nan")] * 2)))
        add(f"{k} matches summary within {CI_TOL}", diff <= CI_TOL, f"recomputed {rec[k]}, max diff {diff:.5f}")
    reported = summary.get("verdict", "")
    add("verdict matches", reported.split(":")[0] == rec["verdict"], f"recomputed {rec['verdict']}, reported {reported}")
    return checks, rec


def corruptions(rows):
    out = []
    r = copy.deepcopy(rows)
    r[3], r[40] = r[40], r[3]
    out.append(("reorder: swap rows 4 and 41", r, None))
    r = copy.deepcopy(rows)
    r[10]["del_zero_IDG"] += 0.05
    out.append(("score change: del_zero_IDG of row 11 plus 0.05", r, None))
    r = copy.deepcopy(rows)
    r[20]["del_blur_IG"], r[20]["del_blur_IDG"] = r[20]["del_blur_IDG"], r[20]["del_blur_IG"]
    out.append(("score swap: IG and IDG blur AUCs of row 21", r, None))
    r = copy.deepcopy(rows)
    r[5] = dict(r[5], file="ILSVRC2012_val_00009111.JPEG", rank=0)
    out.append(("membership change: replace row 6 with a development image", r, "membership"))
    r = copy.deepcopy(rows)
    r.pop(30)
    out.append(("membership change: drop row 31", r, "membership"))
    r = copy.deepcopy(rows)
    r[50]["label"] = 0 if r[50]["label"] != 0 else 217
    out.append(("label flip: row 51 label set to another class", r, None))
    return out


def main():
    paths = {p: os.path.join(PKG, p) for p in (
        "results/run-2/per_image.jsonl", "results/run-2/progress.jsonl", "results/run-2/summary.json",
        "results/baseline/per_image.jsonl", "results/run-1/per_image.jsonl", "results/freeze.json",
        "results/receipts/run-2.json.gz")}
    rows = read_jsonl(paths["results/run-2/per_image.jsonl"])
    progress = read_jsonl(paths["results/run-2/progress.jsonl"])
    summary = json.load(open(paths["results/run-2/summary.json"]))
    dev_files = {r["file"] for r in read_jsonl(paths["results/baseline/per_image.jsonl"])}

    checks, rec = check_rows(rows, progress, summary, dev_files)

    freeze = json.load(open(paths["results/freeze.json"]))
    receipt = json.loads(gzip.open(paths["results/receipts/run-2.json.gz"]).read())
    runner_hash = next(iter(receipt.get("input_sha256", {}).values()), None)
    checks.append({"name": "receipt runner sha256 equals sealed runner sha256",
                   "ok": runner_hash == freeze["files"].get("scripts/run_protocol.py"),
                   "detail": f"receipt {runner_hash}"})
    checks.append({"name": "receipt exit code 0", "ok": receipt.get("returncode") == 0, "detail": ""})
    current = {f: sha256(os.path.join(PKG, f)) for f in freeze["files"]}
    changed = [f for f, h in freeze["files"].items() if current[f] != h]
    checks.append({"name": "sealed files unchanged since the seal", "ok": not changed,
                   "detail": f"{len(freeze['files']) - len(changed)} of {len(freeze['files'])} match"})

    run1 = read_jsonl(paths["results/run-1/per_image.jsonl"])
    by_file = {r["file"]: r for r in rows}
    diffs = [abs(a[k] - by_file[a["file"]][k]) for a in run1 for k in FIELDS + ["early_rise_0.2"]]
    checks.append({"name": "run-1 partial rows match run-2 within 1e-4",
                   "ok": all(a["file"] in by_file for a in run1) and max(diffs) <= 1e-4,
                   "detail": f"{len(run1)} rows, max diff {max(diffs):.2e}"})

    tests = []
    for name, bad, _kind in corruptions(rows):
        c, _ = check_rows(bad, progress, summary, dev_files)
        failed = [x["name"] for x in c if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4]})

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {p: sha256(a) for p, a in paths.items()},
        "passed": passed,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["primary_mean_delta"], **rec},
    }
    if "--dry" in sys.argv:
        print(json.dumps([c for c in checks if not c["ok"]], indent=1))
        print([(t["name"], t["rejected"]) for t in tests])
        return
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruption": [(t["name"], t["rejected"]) for t in tests]}, indent=1))


if __name__ == "__main__":
    main()
