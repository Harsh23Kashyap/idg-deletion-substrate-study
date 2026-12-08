"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ROWS = os.path.join("results", "run-2", "per_image.jsonl")
SAVED_CASE = "ILSVRC2012_val_00025890.JPEG"
# Names from the torchvision ImageNet category list at each row's label index.
CLASSES = {"n01440764": "tench", "n02102040": "English springer", "n02979186": "cassette player", "n03000684": "chain saw",
           "n03028079": "church", "n03394916": "French horn", "n03417042": "garbage truck", "n03425413": "gas pump",
           "n03445777": "golf ball", "n03888257": "parachute"}
FIELDS = ("del_zero_IG", "del_zero_IDG", "del_blur_IG", "del_blur_IDG")


def cases():
    out = []
    for line in open(os.path.join(PKG, ROWS)):
        r = json.loads(line)
        out.append({"file": r["file"], "wnid": r["wnid"], "class_name": CLASSES[r["wnid"]], "rank": r["rank"],
                    **{k: r[k] for k in FIELDS}, "early_rise_ge_0_8": r["early_rise_0.2"] >= 0.8})
    assert len(out) == 70
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims]}
    data["cases"] = cases()
    data["saved_case"] = SAVED_CASE
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
