# Trained-checkpoint storage

This directory holds (or will hold) all binary model files for the project.

The current Git repo **does not** commit these files (see `.gitignore`). They
are tracked as Git LFS pointers in `MODEL_ZOO.md`.

To populate this folder:

```bash
# 1. either run the training yourself
python src/training/train_mobilenet_pytorch.py --data_dir /path/to/data

# 2. or pull the pre-trained weights from the URLs listed in ../MODEL_ZOO.md
```

---

## Files

| File | Description | Size |
|---|---|---|
| `mobilenet_pytorch_best.pth` | PyTorch weights, best checkpoint (FP32) | 16.2 MB |
| `mobilenet_pytorch_epoch30.pth` | PyTorch weights, final-epoch | 10.4 MB |
| `mobilenet_v2.pt` | TorchScript-Lite version for Android | 16.7 MB |
| `mobilenet_from_h5.pt` | PyTorch port from Keras `.h5` | 16.6 MB |
| `cnn_245_epoch30.h5` | baseline plain-CNN weights | 91.3 MB |
| `mobilenet_245_epoch30.h5` | TF/Keras MobileNetV2 weights | 12.5 MB |

After downloading, verify with:

```bash
sha256sum -c CHECKSUMS.txt   # on Linux/macOS
Get-FileHash -Algorithm SHA256 *  # on Windows PowerShell
```
