"""Shared pieces for the IG vs IDG deletion study: data selection, model, attributions, deletion AUC."""
import os

import numpy as np
import torch
from PIL import Image
from captum.attr import IntegratedGradients
from safetensors.torch import load_file
from scipy.ndimage import gaussian_filter
from torchvision import models, transforms

from src.third_party import saliencyMethods as sm

ROOT = os.path.expanduser("../..")
VAL_DIR = os.path.join(ROOT, "cache/datasets/imagenette2-320/imagenette2-320/val")
WEIGHTS = os.path.join(ROOT, "cache/models/torchvision-resnet101-imagenet1k-v2/resnet101-cd907fc2.safetensors")
WEIGHTS_SHA256 = "d1842bf3eda4c6bc902af8295f6aa8ecba5abfd3a9fa9022d7fdf09df660cb7d"

WNID_TO_INDEX = {
    "n01440764": 0, "n02102040": 217, "n02979186": 482, "n03000684": 491, "n03028079": 497,
    "n03394916": 566, "n03417042": 569, "n03425413": 571, "n03445777": 574, "n03888257": 701,
}
HW = 224
STEPS = 50
BATCH = 50

to_tensor = transforms.Compose([transforms.Resize((HW, HW)), transforms.CenterCrop(HW), transforms.ToTensor()])
normalize = transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])


def load_model():
    torch.set_grad_enabled(True)
    model = models.resnet101(weights=None)
    model.load_state_dict(load_file(WEIGHTS))
    return model.eval()


def load_image(path):
    img = Image.open(path)
    t = to_tensor(img)
    if t.shape != (3, HW, HW):
        return None
    return normalize(t).unsqueeze(0)


def select_images(model, ranks, val_dir=VAL_DIR):
    """Per class, walk files in sorted order, keep RGB images R101 classifies correctly, return those at the given ranks."""
    chosen = []
    for wnid in sorted(WNID_TO_INDEX):
        label = WNID_TO_INDEX[wnid]
        rank = 0
        for name in sorted(os.listdir(os.path.join(val_dir, wnid))):
            if rank > max(ranks):
                break
            x = load_image(os.path.join(val_dir, wnid, name))
            if x is None:
                continue
            with torch.no_grad():
                pred = int(model(x).argmax(1))
            if pred != label:
                continue
            if rank in ranks:
                chosen.append({"wnid": wnid, "file": name, "label": label, "rank": rank})
            rank += 1
    return chosen


def attribution(method, x, model, target):
    if method == "IG":
        a = IntegratedGradients(model).attribute(x, 0, target=target, n_steps=STEPS, internal_batch_size=BATCH)
        a = a.squeeze().detach()
    elif method == "IDG":
        a = sm.IDG(x, model, STEPS, BATCH, 0, "cpu", target).detach()
    else:
        raise ValueError(method)
    return np.abs(a.numpy().sum(axis=0))


def gkern(klen=11, nsig=5):
    inp = np.zeros((klen, klen))
    inp[klen // 2, klen // 2] = 1
    k = gaussian_filter(inp, nsig)
    kern = np.zeros((3, 3, klen, klen))
    for c in range(3):
        kern[c, c] = k
    return torch.from_numpy(kern.astype("float32"))


_KERN = gkern()


def substrate(name, x):
    if name == "zero":
        return torch.zeros_like(x)
    if name == "blur":
        return torch.nn.functional.conv2d(x, _KERN, padding=_KERN.shape[-1] // 2)
    raise ValueError(name)


def auc(arr):
    return float((arr.sum() - arr[0] / 2 - arr[-1] / 2) / (arr.shape[0] - 1))


def deletion_curve(model, x, saliency, substrate_name, step=HW, batch=BATCH):
    """Remove pixels in order of decreasing saliency, step pixels at a time; softmax score of the original top class."""
    n_pix = HW * HW
    n_steps = (n_pix + step - 1) // step
    with torch.no_grad():
        target = int(model(x).argmax(1))
        start = x.clone().numpy().reshape(3, n_pix)
        finish = substrate(substrate_name, x).numpy().reshape(3, n_pix)
        order = np.flip(np.argsort(saliency.reshape(-1, n_pix), axis=1), axis=-1)[0]
        scores = np.zeros(n_steps + 1)
        scores[0] = torch.softmax(model(x), 1)[0, target].item()
        imgs = []
        for i in range(n_steps):
            coords = order[step * i: step * (i + 1)]
            start[:, coords] = finish[:, coords]
            imgs.append(torch.from_numpy(start.reshape(1, 3, HW, HW).copy()))
        for b in range(0, n_steps, batch):
            out = torch.softmax(model(torch.cat(imgs[b:b + batch])), 1)[:, target].numpy()
            scores[1 + b: 1 + b + len(out)] = out
    return scores


def early_rise_fraction(model, x, target, alpha_cut=0.2):
    """Share of the straight-path logit rise reached by alpha_cut, from 50 uniform steps (the saturation IDG assumes)."""
    alphas = torch.linspace(0, 1, STEPS).reshape(STEPS, 1, 1, 1)
    with torch.no_grad():
        logits = model(alphas * x)[:, target].numpy()
    total = logits[-1] - logits[0]
    k = int(np.searchsorted(np.linspace(0, 1, STEPS), alpha_cut))
    return float((logits[k] - logits[0]) / total) if total != 0 else float("nan")


def paired_bootstrap_ci(d, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    d = np.asarray(d, dtype=float)
    means = rng.choice(d, size=(n_boot, len(d)), replace=True).mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))
