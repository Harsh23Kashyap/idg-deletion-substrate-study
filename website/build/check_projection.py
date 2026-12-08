"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = {}
    for line in open(os.path.join(PKG, "results", "run-2", "per_image.jsonl")):
        r = json.loads(line)
        rows[r["file"]] = r
    if len(data["cases"]) != len(rows):
        problems.append(f"{len(data['cases'])} cases projected, {len(rows)} rows in results")
    for case in data["cases"]:
        r = rows.get(case["file"])
        if r is None:
            problems.append(f"case {case['file']} not in results")
            continue
        for k in ("wnid", "rank", "del_zero_IG", "del_zero_IDG", "del_blur_IG", "del_blur_IDG"):
            if case[k] != r[k]:
                problems.append(f"case {case['file']} field {k} differs")
        if case["early_rise_ge_0_8"] != (r["early_rise_0.2"] >= 0.8):
            problems.append(f"case {case['file']} early rise flag differs")
    if data["saved_case"] not in rows:
        problems.append("saved case not in results")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
