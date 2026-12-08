# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop, macOS 26.7.3, CPU only.

## Tools

- Python 3.12.13 through uv 0.11.31. Pins in `environment/pyproject.toml`: torch 2.15.0, torchvision 0.29.2, captum 0.9.0, numpy 2.2.6, scipy 1.15.3, pillow 13.0.0, safetensors 0.8.0, pytest 9.2.0. Full resolution (51 packages) in `environment/uv.lock`, sha256 786fa7f161cfcc16ee70df87ff851f7f48532e25c1ff8b15d723abf37bac7dbf.
- Install commands used: `cd environment && UV_CACHE_DIR=<root>/cache/uv uv lock && uv sync`.

## Pinned inputs

| Input | Source | Revision | sha256 |
|---|---|---|---|
| Imagenette 320 px archive (341,663,724 bytes) | https://s3.amazonaws.com/fast-ai-imageclas/imagenette2-320.tgz | as downloaded 2026-12-02 | 569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c |
| ResNet101 IMAGENET1K_V2 pickle (deleted after conversion) | https://download.pytorch.org/models/resnet101-cd907fc2.pth | torchvision 0.29.2 weights entry | cd907fc2a0de2292b2ba2b27d2216bc672d84632d1cf20058d01c0c03b5e020e |
| Same weights as safetensors (626 tensors, each checked equal in dtype, shape and value) | made by `scripts/convert_weights.py` | n/a | d1842bf3eda4c6bc902af8295f6aa8ecba5abfd3a9fa9022d7fdf09df660cb7d |
| IDG code | https://github.com/chasewalker26/Integrated-Decision-Gradients | 2c530596948cb58140a9bb40c64f479de0568e15 | `saliencyMethods.py` copied unchanged to `src/third_party/` |

The archive and the weights live in the shared cache (`cache/datasets/imagenette2-320/`, `cache/models/torchvision-resnet101-imagenet1k-v2/`), not in this package. Only the `val/` folder was extracted.

## Preflight

- `pytest tests`: 8 of 8 passed (deletion ordering on a toy model, AUC, blur substrate, bootstrap, runner verdict rules, seal refusal, overwrite refusal).
- Baseline on the development slice ran in 895 s for 10 images. Mean seconds per image: IG attribution 8.8, IDG attribution 15.1, one deletion curve 29.0.
- Sealed run cost (estimate from those timings): 2 attributions plus 4 deletion curves, about 140 s per image, so about 2.7 hours for 70 images plus image selection. Disk: under 1 MB of results.
