"""Download torchvision ResNet101 IMAGENET1K_V2 once, convert the pickle to safetensors, check equality, delete the pickle."""
import hashlib
import json
import os
import sys
import urllib.request

import torch
from safetensors.torch import load_file, save_file

URL = "https://download.pytorch.org/models/resnet101-cd907fc2.pth"
OUT_DIR = os.path.expanduser("../../cache/models/torchvision-resnet101-imagenet1k-v2")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    st_path = os.path.join(OUT_DIR, "resnet101-cd907fc2.safetensors")
    if os.path.exists(st_path):
        print("exists", st_path, sha256(st_path))
        return
    pth = os.path.join(OUT_DIR, "resnet101-cd907fc2.pth")
    urllib.request.urlretrieve(URL, pth)
    pth_sha = sha256(pth)
    # torchvision names the file by the first 8 hex digits of its sha256
    if not pth_sha.startswith("cd907fc2"):
        sys.exit(f"sha256 mismatch: {pth_sha}")
    state = torch.load(pth, weights_only=True, map_location="cpu")
    save_file({k: v.contiguous() for k, v in state.items()}, st_path)
    back = load_file(st_path)
    assert set(back) == set(state)
    for k, v in state.items():
        assert back[k].dtype == v.dtype and back[k].shape == v.shape and torch.equal(back[k], v), k
    st_sha = sha256(st_path)
    os.remove(pth)
    rec = {"source_url": URL, "pickle_sha256": pth_sha, "safetensors_sha256": st_sha, "tensors": len(state)}
    with open(os.path.join(OUT_DIR, "conversion.json"), "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
