"""Check an exported case card against the site's data.json. Usage: python3 website/tools/check_export.py <card.json>

Exit 0 when the card's provenance matches data.json and every value equals the projected per-image row
(or the cohort mean of those rows); exit 1 with the reasons otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("del_zero_IG", "del_zero_IDG", "del_blur_IG", "del_blur_IDG")
TOL = 1e-9


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no data.json found next to the site")


def check_values(label, got, want, problems):
    for k in FIELDS:
        if abs(got.get(k, float("nan")) - want[k]) > TOL:
            problems.append(f"{label}: {k} {got.get(k)} != {want[k]}")
    for k, expect in (("D_zero", want["del_zero_IG"] - want["del_zero_IDG"]), ("D_blur", want["del_blur_IG"] - want["del_blur_IDG"])):
        if abs(got.get(k, float("nan")) - expect) > TOL:
            problems.append(f"{label}: {k} does not follow from the four scores")
    if abs(got.get("change", float("nan")) - (got.get("D_zero", 0) - got.get("D_blur", 0))) > TOL:
        problems.append(f"{label}: change is not D_zero minus D_blur")


def main(path):
    card = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 differs from data.json")
    if card.get("package_version") != data["package_version"]:
        problems.append("card package_version differs from data.json")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append(f"claim ids {card.get('claim_ids')} not all in data.json")
    rows = {c["file"]: c for c in data["cases"]}
    case = card.get("case", {})
    if case.get("file") not in rows:
        problems.append(f"case file {case.get('file')} is not a cohort image")
    else:
        check_values("case", case, rows[case["file"]], problems)
    compare = card.get("compare", {})
    if "cohort_mean" in compare:
        n = len(data["cases"])
        mean = {k: sum(c[k] for c in data["cases"]) / n for k in FIELDS}
        check_values("cohort mean", compare["cohort_mean"], mean, problems)
    elif "case" in compare and compare["case"].get("file") in rows:
        check_values("compared case", compare["case"], rows[compare["case"]["file"]], problems)
    else:
        problems.append("compare block missing or names an unknown image")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
