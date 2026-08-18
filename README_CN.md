# 轻量级边缘 AI 垃圾自动分类系统

> **边缘 AI · 计算机视觉 · 模型压缩 · 移动端部署**

本仓库对应本科毕业设计《基于轻量化神经网络模型的垃圾自动分类系统》(燕山大学, 2025)。端到端实现了基于轻量级 CNN (MobileNetV2 / ResNet / 自构 CNN) 的 245 类垃圾分类模型，并将其通过 PyTorch Mobile 部署到 Android 手机端。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-1.9%2B-orange)](https://pytorch.org)
[![Android](https://img.shields.io/badge/Android-API%2021%2B-green)](https://developer.android.com)

---

## 📌 项目亮点

| 项目 | 详情 |
|---|---|
| **任务** | 单标签图像分类，245 个细粒度类别（可回收 / 有害 / 厨余 / 其他） |
| **主干网络** | MobileNetV2（ImageNet 预训练）、ResNet、自构 CNN |
| **框架** | PyTorch 1.9+ · TensorFlow / Keras 2.x · PyTorch Mobile (Lite) |
| **部署平台** | Android App，支持**相册选图**与**实时摄像头**识别（基于 CameraX）|
| **训练数据** | 6,000+ 张图片，245 类，约 9 GB（见 `DATA.md`） |
| **最优模型** | 约 16 MB (MobileNetV2, FP32)，可直接在手机上运行 |
| **推理延迟（手机）** | Snapdragon 7xx 系列约 50–80 ms |

---

## 📂 目录结构

```
kbber-edgeai-trash-classifier/
├── README.md                ← 本文件（英文）
├── README_CN.md             ← 当前文件（中文）
├── LICENSE                  ← MIT 协议
├── CITATION.cff             ← 学术引用
├── requirements.txt         ← 所有 Python 依赖
├── DATA.md                  ← 数据集获取说明
├── MODEL_ZOO.md             ← 训练好的权重下载链接
│
├── src/
│   ├── models/
│   │   └── mobilenet_pytorch.py     ← MobileNetV2 + 三层 MLP 头
│   ├── training/
│   │   ├── train_mobilenet_tensorflow.py
│   │   ├── train_mobilenet_pytorch.py
│   │   ├── train_resnet_tensorflow.py
│   │   ├── train_cnn_tensorflow.py
│   │   ├── convert_h5_to_pytorch.py ← TF ↔ PyTorch 权重桥接
│   │   ├── export_pytorch_mobile.py  ← torch.jit.trace + 移动端优化
│   │   └── export_pytorch_mobile_fixed.py
│   ├── inference/
│   │   └── predict.py              ← 命令行单图预测
│   ├── desktop_demo/
│   │   └── desktop_gui_pytorch.py  ← 本地 PyQt5 演示窗口
│   └── utils/
│       ├── data_read.py
│       ├── dataset_split.py
│       ├── data_utils_pytorch.py
│       ├── gradcam.py              ← 类激活图可视化
│       ├── remove_duplicate.py
│       ├── validate_images.py
│       ├── image_crawler.py
│       └── jpeg2jpg.py
│
├── android/                          ← 完整 Android Studio 工程（Gradle）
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
│           │   ├── imagenet_classes.txt     ← 1000 类 ImageNet
│           │   └── trash_classes_245.txt    ← 245 类中文垃圾分类
│           ├── java/com/classify/myapplication/
│           │   ├── MainActivity.java
│           │   ├── LoginActivity.java
│           │   ├── RealtimeDetectActivity.java
│           │   └── ImageNetClasses.java
│           └── res/             (layouts / drawables / mipmap / values / xml)
│
├── docs/
│   └── training_plots/
│       ├── mobilenet_pytorch_loss_acc.png
│       ├── mobilenet_tensorflow_loss_acc.png
│       ├── cnn_loss_acc.png
│       └── fig1_overview.png
│
└── tests/                ← pytest 单元测试（建设中）
```

---

## 🚀 训练快速上手

```bash
# 1. 安装依赖（Python 3.8+）
pip install -r requirements.txt

# 2. 获取数据集（详见 DATA.md），目录结构应为
#   data/
#     class_000/  *.jpg
#     class_001/  *.jpg
#     ...
#     class_244/  *.jpg

# 3. 训练
python src/training/train_mobilenet_pytorch.py \
    --data_dir ./data \
    --epochs 30 \
    --batch_size 64 \
    --lr 1e-3
```

训练好的 `mobilenet_pytorch_best.pth` 会被保存到 `models/`。

---

## 📱 Android 部署快速上手

```bash
# 1. 导出为 PyTorch Mobile 格式
python src/training/export_pytorch_mobile.py
# → 产物: android/app/src/main/assets/mobilenet_v2.pt

# 2. 用 Android Studio 打开 android/ 目录，编译并安装到真机 (API ≥ 21)

# 3. App 提供三种模式：
#    - 相册选图          （离线单图）
#    - 拍照              （离线单图）
#    - 实时检测          （CameraX 视频流）
```

内置两个模型槽：
1. `mobilenet_v2.pt` — **垃圾分类模型**（245 类）
2. `mobilenet_v3.pt` / `resnet18.pt` — ImageNet 兜底模型（1000 类）

你也可以把自己的 `.pt` 文件丢到 `android/app/src/main/assets/`，然后修改 `MainActivity.java` 里的单选按钮映射。

---

## 📊 复现结果

所有训练脚本使用 `seed = 123`。在单张 RTX-3060 上、采用 `DATA.md` 中描述的数据集，结果与 `docs/training_plots/` 中的曲线误差应在 ±0.5% Top-1 内。

| 主干网络 | Top-1 验证准确率 | 模型大小 | 推理时间 (Snapdragon 778G) |
|---|---|---|---|
| **MobileNetV2** (本项目) | **~92 %** | 16.2 MB | ~65 ms |
| ResNet-18 (对照) | ~89 % | 44.7 MB | ~120 ms |
| 自构 CNN | ~75 % | 91.3 MB | 未部署 |

详见 `docs/training_plots/` 下完整的 loss / accuracy 曲线。

---

## 🔧 模块间的衔接关系

```
        ┌────────────────────┐
        │  垃圾分类数据集     │
        │  (245 类, ~6k 张)  │
        └────────┬───────────┘
                 │  image_dataset_from_directory
                 ▼
   ┌──────────────────────────────┐
   │  主干 (MobileNetV2)          │
   │  + 1024-d → 512-d → 245-d    │
   └────────────┬─────────────────┘
                │  Cross-Entropy
                ▼
   ┌──────────────────────────────┐
   │  最优权重 (.pth)             │
   └────────────┬─────────────────┘
                │  torch.jit.trace + optimize_for_mobile
                ▼
   ┌──────────────────────────────┐
   │  PyTorch Mobile (.ptl)       │
   │  via PyTorch Lite 加载       │
   └────────────┬─────────────────┘
                │  /assets/
                ▼
   ┌──────────────────────────────┐
   │  Android App                 │
   │  (CameraX + LiteModuleLoader)│
   └──────────────────────────────┘
```

---

## 🧪 可扩展方向

- **边缘 AI**：尝试 int8 量化，观察精度 / 延迟 trade-off。工具：`torch.quantization`、ONNX Runtime Mobile
- **CV 研究**：加入注意力机制（SE-block、CBAM），结合扩散式细化思路
- **移动 UI**：CameraX 实时模式可以用 NCNN / MNN 后端替代，进一步压缩体积

---

## 🗺️ Roadmap / 已知局限

- [ ] pytest 单元测试 (建设中，见 `tests/`)
- [ ] 增加 TFLite 导出（目前仅 PyTorch Mobile）
- [ ] INT8 量化脚本
- [ ] 245 类验证集的混淆矩阵图
- [ ] 训练脚本合并为统一的 `train.py` 入口

---

## 📜 引用

```bibtex
@misc{xue2025edgeai,
  title  = {基于轻量化神经网络模型的垃圾自动分类系统},
  author = {薛丁天},
  year   = {2025},
  note   = {本科毕业设计, 燕山大学; 代码: \url{https://github.com/KBber/...}}
}
```

---

## 📝 协议

**MIT License** — 见 [`LICENSE`](LICENSE)。

---

## 🙏 致谢

- 燕山大学 计算机科学与技术学院 指导教师
- 公开的 245 类 垃圾分类数据集（来源见 `DATA.md`）
- PyTorch Mobile / Lite 官方文档
