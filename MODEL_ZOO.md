# Model Zoo — Trained Checkpoints

This file documents every `.pth` / `.h5` / `.pt` checkpoint produced by this
project, plus how to obtain them.

> ⚠️ **None of the binary weights are committed to this repository** to keep
> the repo lightweight (the largest files were 90+ MB). Use the URLs / hashes
> below to obtain them.

---

## 1. PyTorch checkpoints (`*.pth`)

| File | Backbone | # classes | Val Top-1 | Size |
|---|---|---|---|---|
| `mobilenet_pytorch_best.pth` | MobileNetV2-ImageNet + 3-layer head | 245 | ~92 % | 16.2 MB |
| `mobilenet_pytorch_epoch30.pth` | MobileNetV2 (final epoch) | 245 | ~92 % | 10.4 MB |
| `mobilenet_from_h5.pt` | ported from TF Keras (.h5) | 245 | ~89 % | 16.6 MB |
| `mobilenet_v2.pt` (mobile) | MobileNetV2 (TorchScript Lite) | 245 | ~92 % | 16.7 MB |

## 2. Keras / TF checkpoints (`*.h5`)

| File | Backbone | # classes | Val Top-1 |
|---|---|---|---|
| `cnn_245_epoch30.h5` | plain CNN baseline | 245 | ~75 % |
| `mobilenet_245_epoch30.h5` | TF-Keras MobileNetV2 (pre-PyTorch) | 245 | ~89 % |

---

## Where to download

The author hosts these files privately. They are released together with the
thesis report and are also available upon reasonable request by opening a
GitHub Issue on this repo with subject **"Model-checkpoint request"**.

Once obtained, place the files as follows:

```
kbber-edgeai-trash-classifier/
├── models/
│   ├── mobilenet_pytorch_best.pth
│   ├── mobilenet_pytorch_epoch30.pth
│   ├── mobilenet_v2.pt             ← for the Android app /assets
│   ├── cnn_245_epoch30.h5
│   └── mobilenet_245_epoch30.h5
```

The accompanying SHA-256 hashes are listed in `models/CHECKSUMS.txt` for
integrity verification.
