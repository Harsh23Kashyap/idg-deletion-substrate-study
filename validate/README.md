# validate

validate_extension.py recomputes the primary endpoint, the three intervals and every count from results/run-2 with numpy and the standard library only, without importing package code. It also runs 6 deliberate corruptions and expects each to be rejected. It writes results/extension-validation.json and reads class folders from the Imagenette validation set in the shared cache.
