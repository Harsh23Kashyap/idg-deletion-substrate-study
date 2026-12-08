# Data and licenses

| Item | Source | Version or hash | License or terms | Shipped here |
|---|---|---|---|---|
| Our code (src/idg_lib.py, scripts, tests, validate, rerun, website) | this study | this package | MIT (LICENSE) | yes |
| saliencyMethods.py | https://github.com/chasewalker26/Integrated-Decision-Gradients | commit 2c530596948cb58140a9bb40c64f479de0568e15 | BSD 3-Clause, Copyright (c) 2023 Chase Walker | yes, unchanged, in src/third_party |
| Paper | https://arxiv.org/abs/2305.20052v2 | v2 | arXiv distribution terms | no, cited only |
| Imagenette 320 px | https://github.com/fastai/imagenette | archive sha256 569b4497c98db6dd29f335d1f109cf315fe127053cedf69010d047f0188e158c | Apache 2.0 (repository LICENSE); the images are an ImageNet subset, so ImageNet terms of use also apply | no; per-image scores and file names only |
| ResNet101 IMAGENET1K_V2 weights | torchvision 0.29.2 | safetensors sha256 d1842bf3eda4c6bc902af8295f6aa8ecba5abfd3a9fa9022d7fdf09df660cb7d | torchvision code BSD 3-Clause; weights trained on ImageNet, whose terms apply | no; downloaded by scripts/convert_weights.py |
| Python dependencies | environment/uv.lock | torch 2.15.0, torchvision 0.29.2, captum 0.9.0 | each package's own license | no; installed by uv sync |
| Site build tools | website/package-lock.json | vite, typescript | MIT and Apache 2.0 | no; installed by npm ci |

The site shows no Imagenette images, only class names, file names and deletion scores.
