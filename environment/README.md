# Environment setup

1. Install uv (https://docs.astral.sh/uv/). From this folder run `uv sync`. It creates `.venv` with Python 3.12 and the exact versions in `uv.lock`.
2. Data: download https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz into `<root>/cache/datasets/imagenette2-320/`, check sha256 569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c, then `tar -xzf imagenette2-320.tgz imagenette2-320/val`.
3. Weights: from the package folder run `environment/.venv/bin/python scripts/convert_weights.py`. It downloads the torchvision pickle, loads it with `weights_only=True`, writes safetensors to `<root>/cache/models/torchvision-resnet101-imagenet1k-v2/`, checks every tensor and deletes the pickle. Expected safetensors sha256: d1842bf3eda4c6bc902af8295f6aa8ecba5abfd3a9fa9022d7fdf09df660cb7d.
4. Tests: `environment/.venv/bin/python -m pytest -q tests`.

`<root>` is `../..`; the paths are set in `src/idg_lib.py`. No GPU, no credentials and no network access are needed after steps 2 and 3.
