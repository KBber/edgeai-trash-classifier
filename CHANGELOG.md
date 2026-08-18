# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep-a-Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres loosely to [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2025-06-01

### Added
- Initial public release.
- Three training scripts: PyTorch (preferred), TF/Keras, baseline CNN.
- Cross-framework weight-portability script (`convert_h5_to_pytorch.py`).
- MobileNetV2 + custom 3-layer MLP head (`models/mobilenet_pytorch.py`).
- PyTorch-Lite export pipeline (`export_pytorch_mobile*.py`).
- Full Android Gradle project supporting 245-class classification.
- Real-time CameraX detection loop with throttling (`RealtimeDetectActivity.java`).
- Offline single-image classification from gallery / camera (`MainActivity.java`).
- PyQt5 desktop GUI for local visual verification (`desktop_demo/desktop_gui_pytorch.py`).
- Single-image CLI predictor (`src/inference/predict.py`).
- Utilities for data hygiene (validation, deduplication, JPEG normalisation).

### Notes
- Trained `.pth` / `.h5` / `.pt` checkpoints are intentionally **not**
  committed. See `MODEL_ZOO.md` for download instructions.
