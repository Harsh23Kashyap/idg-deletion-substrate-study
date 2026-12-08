# Deletion substrate and Integrated Decision Gradients

A sealed study of one paper: Integrated Decision Gradients (IDG), Walker, Jha, Chen and Ewetz, AAAI 2024 (arXiv 2305.20052v2). The authors' code is used at commit 2c53059 (BSD 3-Clause).

## Question

The paper reports that IDG gets a lower RISE deletion AUC than Integrated Gradients (IG). Does that advantage depend on what the deleted pixels are replaced with: 0 in normalised space (the attribution baseline, which is the ImageNet mean colour) or a blurred copy of the image?

## Finding

Label: separately implemented local validation.

On 70 of 70 sealed images (Imagenette validation, 10 classes, 7 images each, ResNet101 IMAGENET1K_V2, 50 steps), with D = deletion AUC of IG minus deletion AUC of IDG:

- Zero substrate: mean D 0.105 (95% bootstrap 0.075 to 0.136); IDG lower on 58 of 70.
- Blur substrate (11 x 11, sigma 5): mean D 0.044 (0.016 to 0.073); IDG lower on 48 of 70.
- Primary endpoint, D_zero minus D_blur: 0.060, 95% interval 0.023 to 0.100. The lower bound is above 0, so the sealed verdict is H1: IDG's advantage is smaller under blur. 22 of 70 images are discordant.

The control is IG with the same model, images, baseline, steps and substrates. Mean AUC under zero: IG 0.219, IDG 0.114. Under blur: IG 0.471, IDG 0.426.

## What was reproduced, extended and built

- Reproduced (actual local execution, 10 development images, zero substrate): IG 0.144, IDG 0.110 against the paper's 0.181 and 0.108 on 5000 ImageNet images; IDG lower on 7 of 10; within the tolerance set before the run.
- Extended and measured: the sealed 70-image substrate comparison above (PROTOCOL.md, AMENDMENT-1.md).
- Checked: an independent validator recomputed every number from the per-image rows and rejected 6 of 6 deliberate corruptions. A clean rerun of 2 of 70 images matched on 10 of 10 fields (label: clean rerun, partial).
- The site (website/) lets a reader filter by class, open one image's four deletion scores, compare it with another image or the cohort mean, and export a case card that website/tools/check_export.py checks against the site data.

## Run it

Run commands from this folder.

1. Environment: follow environment/README.md (uv sync, Imagenette 320 px download with its sha256, weight conversion).
2. Tests: `environment/.venv/bin/python -m pytest -q tests`
3. Validator: `environment/.venv/bin/python validate/validate_extension.py` (needs the Imagenette validation images)
4. Partial rerun: `environment/.venv/bin/python -B rerun/rerun_subset.py "$(mktemp -d)" 8 69`, then `environment/.venv/bin/python rerun/compare_rerun.py <that folder> <new record.json>`
5. Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

actual local execution (baseline), locally frozen (protocol seal in results/freeze.json), separately implemented local validation (primary result), clean rerun (2 of 70 images), locally QA checked (site, 39 of 39 checks), awaiting deployment (site).

## Limits

- One model, 10 Imagenette classes, 70 images, one baseline, 50 steps, two substrates, CPU float32. Nothing here covers the paper's other models or metrics or the full ImageNet validation set.
- The primary interval is wide, so the sign of the shrink is supported but not its size.
- Blur raises both methods' AUCs, so part of the smaller absolute D may come from a compressed score range. The sealed endpoint is an absolute difference; no relative measure was registered.
- This is a difference in test setup, not a contradiction of the paper: the paper's zero-substrate ordering held here.
- A full 70-image clean rerun has not been run.

## Licenses and credits

Our code: MIT (LICENSE). src/third_party/saliencyMethods.py is copied unchanged from the authors' repository under BSD 3-Clause. Data and model terms are in DATA_AND_LICENSES.md; other credits in THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
