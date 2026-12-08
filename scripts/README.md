# scripts

- convert_weights.py: downloads the torchvision ResNet101 IMAGENET1K_V2 pickle, loads it with weights_only=True, writes safetensors to the shared cache and deletes the pickle.
- run_baseline.py: the 10-image baseline check (zero substrate).
- run_protocol.py: the sealed 70-image runner.
- launch_extension.py: starts run_protocol.py into a named results folder and records the receipt.
