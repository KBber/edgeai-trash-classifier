# Lightweight Edge-AI Garbage Classification System

**端侧垃圾分类 · Edge classification**

Windows 在仓库根目录运行 [`tools/start.cmd`](tools/start.cmd)，创建 .venv、安装依赖并检查冲突，不自动训练或调用外部服务。

从 [`src/training/train_mobilenet_pytorch.py`](src/training/train_mobilenet_pytorch.py) 开始。检查类别顺序、训练入口及移动端导出结果，训练数据留在本地。 [协作与版本规范](AGENTS.md)

> **Edge-AI · Computer Vision · Model Compression · Mobile Deployment**

An end-to-end image classification pipeline that trains lightweight CNN backbones (MobileNetV2 / ResNet / custom CNN) on a 245-class Chinese garbage-sorting dataset and deploys the resulting model on Android phones via PyTorch Mobile. This repository accompanies the undergraduate graduation thesis “基于轻量化神经网络模型的垃圾自动分类系统”.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-1.9%2B-orange)](https://pytorch.org)
[![Android](https://img.shields.io/badge/Android-API%2021%2B-green)](https://developer.android.com)
[![Reproducible](https://img.shields.io/badge/Reproducible-seed%3D123-lightgrey)](#reproducibility)

---

## 📌 Highlights

| Item | Detail |
|---|---|
| **Task** | Single-label image classification, 245 fine-grained classes mapped to 4 macro categories (recyclable / hazardous / kitchen / residual) |
| **Backbones** | MobileNetV2 (ImageNet-pretrained), ResNet, baseline CNN |
| **Frameworks** | PyTorch 1.9+ · TensorFlow / Keras 2.x · PyTorch Mobile (Lite) |
| **Deployment** | Android app supporting **photo-pick** and **real-time camera** inference (CameraX) |
| **Training data** | 6,000+ images, 245 classes, ~9 GB (see `DATA.md`) |
| **Best model size** | ~16 MB (MobileNetV2, FP32) → ready for edge inference |
| **Inference latency (mobile)** | ~50–80 ms on a Snapdragon 7xx device |

---

## 📂 Repository Layout

```
kbber-edgeai-trash-classifier/
├── README.md                  ← (this file, EN)
├── README_CN.md               ← 中文说明
├── LICENSE                    ← MIT
├── CITATION.cff               ← Academic citation
├── requirements.txt           ← All Python deps
├── DATA.md                    ← Dataset acquisition instructions
├── MODEL_ZOO.md               ← Trained checkpoint links / hashes
│
├── src/
│   ├── models/
│   │   └── mobilenet_pytorch.py     ← MobileNetV2 + 3-layer MLP head
│   ├── training/
│   │   ├── train_mobilenet_tensorflow.py
│   │   ├── train_mobilenet_pytorch.py
│   │   ├── train_resnet_tensorflow.py
│   │   ├── train_cnn_tensorflow.py
│   │   ├── convert_h5_to_pytorch.py ← weight-format bridge TF↔PT
│   │   ├── export_pytorch_mobile.py  ← torch.jit.trace + optimize_for_mobile
│   │   └── export_pytorch_mobile_fixed.py
│   ├── inference/
│   │   └── predict.py              ← single-image CLI predictor
│   ├── desktop_demo/
│   │   └── desktop_gui_pytorch.py  ← PyQt5 GUI for local testing
│   └── utils/
│       ├── data_read.py
│       ├── dataset_split.py
│       ├── data_utils_pytorch.py
│       ├── gradcam.py              ← class activation visualisation
│       ├── remove_duplicate.py
│       ├── validate_images.py
│       ├── image_crawler.py
│       └── jpeg2jpg.py
│
├── android/                          ← Full Android Studio project (Gradle)
│   ├── build.gradle
│   ├── settings.gradle
│   ├── gradle.properties
│   ├── gradlew, gradlew.bat
│   ├── gradle/wrapper/gradle-wrapper.properties
│   ├── local.properties.example
│   └── app/
│       ├── build.gradle
│       ├── proguard-rules.pro
│       └── src/main/
│           ├── AndroidManifest.xml
│           ├── assets/
│           │   ├── imagenet_classes.txt     ← 1000 ImageNet labels
│           │   └── trash_classes_245.txt    ← 245 中文垃圾分类 labels
│           ├── java/com/classify/myapplication/
│           │   ├── MainActivity.java
│           │   ├── LoginActivity.java
│           │   ├── RealtimeDetectActivity.java
│           │   └── ImageNetClasses.java
│           └── res/             (layouts / drawables / mipmap / values / xml)
│
├── docs/
│   ├── training_plots/
│   │   ├── mobilenet_pytorch_loss_acc.png
│   │   ├── mobilenet_tensorflow_loss_acc.png
│   │   ├── cnn_loss_acc.png
│   │   └── fig1_overview.png
│   └── …
│
└── tests/
    └── (pytest unit tests – see ROADMAP.md)
```

---

## 🚀 Quick start (training only)

```bash
# 1. install deps (Python 3.8+)
pip install -r requirements.txt

# 2. get the dataset (see DATA.md) — expected layout
#   data/
#     class_000/  *.jpg
#     class_001/  *.jpg
#     ...
#     class_244/  *.jpg

# 3. train
python src/training/train_mobilenet_pytorch.py \
    --data_dir ./data \
    --epochs 30 \
    --batch_size 64 \
    --lr 1e-3
```

The trained `mobilenet_pytorch_best.pth` will be saved to `models/`.

---

## 📱 Quick start (Android deployment)

```bash
# 1. export the trained model to PyTorch Mobile format
python src/training/export_pytorch_mobile.py
# → produces: android/app/src/main/assets/mobilenet_v2.pt

# 2. open android/ in Android Studio, build & install on a device (≥ API 21)

# 3. the app exposes three modes:
#    - photo pick          (offline single-shot)
#    - camera capture       (offline single-shot)
#    - real-time detection  (CameraX live stream)
```

Two model slots are built-in:
1. `mobilenet_v2.pt` — the **garbage classifier** (245 classes)
2. `mobilenet_v3.pt` / `resnet18.pt` — ImageNet fallback for general inference

You can drop your own `.pt` file into `android/app/src/main/assets/` and update the radio-button mapping in `MainActivity.java`.

---

## 📊 Reproducibility

All training scripts use `seed = 123`. With the dataset described in `DATA.md` on a single RTX-3060, you should obtain results within ±0.5 % Top-1 of the curves shown in `docs/training_plots/`.

| Backbone | Top-1 Val Acc | Model Size | Inference (Snapdragon 778G) |
|---|---|---|---|
| **MobileNetV2** (this repo) | **~92 %** | 16.2 MB | ~65 ms |
| ResNet-18 (baseline) | ~89 % | 44.7 MB | ~120 ms |
| Plain CNN | ~75 % | 91.3 MB | not deployed |

See `docs/training_plots/` for full loss / accuracy curves.

---

## 🔧 How the pieces fit together

```
        ┌────────────────────┐
        │  Trash-Dataset     │
        │  (245 classes,     │
        │  ~6k images)       │
        └────────┬───────────┘
                 │  image_dataset_from_directory
                 ▼
   ┌──────────────────────────────┐
   │  Backbone (MobileNetV2)      │
   │  + 1024-d → 512-d → 245-d    │
   └────────────┬─────────────────┘
                │  Cross-Entropy
                ▼
   ┌──────────────────────────────┐
   │  Best checkpoint (.pth)      │
   └────────────┬─────────────────┘
                │  torch.jit.trace + optimize_for_mobile
                ▼
   ┌──────────────────────────────┐
   │  PyTorch Mobile (.ptl)       │
   │  deployed via PyTorch Lite   │
   └────────────┬─────────────────┘
                │  /assets/
                ▼
   ┌──────────────────────────────┐
   │  Android app (CameraX +      │
   │  LiteModuleLoader)           │
   └──────────────────────────────┘
```

---

## 🧪 What you can extend

- **Edge-AI**: Try quantisation (int8) and look at accuracy / latency trade-off. Tools: `torch.quantization`, ONNX Runtime Mobile.
- **CV research**: Add an attention mechanism (SE-block, CBAM) — would pair nicely with ckn3’s diffusion-style refinement ideas.
- **Mobile UI**: CameraX live mode could be replaced with a NCNN / MNN backend for an even smaller deploy.

---

## 🗺️ Roadmap / known limitations

- [ ] Pytest unit tests for utils (in progress, see `tests/`)
- [ ] Optional TFLite export (currently PyTorch Mobile only)
- [ ] INT8 quantisation script
- [ ] Add confusion-matrix figure for the 245-class validation set
- [ ] Re-organise training scripts to share a single `train.py` entry-point

---

## 📜 Citation

```bibtex
@misc{xue2025edgeai,
  title  = {A Lightweight Edge-AI Vision-Classification System for
            Fine-Grained Garbage Sorting},
  author = {Xue, DingTian},
  year   = {2025},
  note   = {Undergraduate Thesis, Yanshan University; code: \url{https://github.com/KBber/...}}
}
```

See `CITATION.cff` for a machine-readable form.

---

## 📝 License

Released under the **MIT License** — see [`LICENSE`](LICENSE).
You are free to reuse the source code in academic / commercial work provided
you retain the copyright notice.

---

## 🙏 Acknowledgements

- Yanshan University (燕山大学), School of Computer Science — supervisor guidance
- Public 245-class 垃圾分类 dataset (see `DATA.md` for source)
- PyTorch Mobile / Lite documentation
