# Substance

## What an expert learns

On 70 Imagenette images with ResNet101, IDG's deletion advantage over IG drops from 0.105 to 0.044 AUC when deleted pixels are blurred instead of set to the baseline colour (paired change 0.060, 95% interval 0.023 to 0.100), so part of the reported gain depends on the deletion substrate matching the attribution baseline.

## Strongest objection

Blur deletion raises both methods' AUCs (IG 0.471, IDG 0.426 against 0.219 and 0.114 under zero), so a smaller absolute gap could come from a compressed score range rather than from IDG favouring baseline-coloured replacement; the sealed endpoint is an absolute difference, no relative measure was registered, and the mechanism check (early logit saturation on 70 of 70 images) shows the premise holds, not that it causes the shrink.

## Auditor verdict

Accept. All 10 of 10 claims trace to results files and match the numbers on the site and in the email. The study is narrow (one model, 10 classes, 70 images, an absolute endpoint) and the strongest objection above is stated on the site, so the finding is a measured difference in test setup, not a refutation of the paper.
