# Dataset Acquisition — 245-class Chinese Garbage-Sorting Dataset

This project was trained on a public 245-class **Chinese waste-sorting image dataset** containing 4 macro-categories:

| Macro category | # classes | Example sub-classes |
|---|---|---|
| 厨余垃圾 (Kitchen waste) | 65 | 八宝粥, 苹果, 茶叶, 饼干, 面包, 蔬果果皮 |
| 其他垃圾 (Residual waste) | 47 | 塑料袋, 一次性杯子, 卫生纸, 创可贴, 烟蒂 |
| 可回收物 (Recyclable) | 117 | 不锈钢制品, 书本, 塑料制品, 玻璃制品, 织物, 纸制品 |
| 有害垃圾 (Hazardous) | 16 | 指甲油, 杀虫剂, 纽扣电池, 药品包装, 蓄电池, 血压计 |

The full label list used in this repo is in:
`android/app/src/main/assets/trash_classes_245.txt`

---

## Downloading

The original dataset circulated widely on Baidu Netdisk and CSDN. Because of
licensing uncertainty, it is **not** redistributed in this repository.

You can obtain it via:

1. (原版) Baidu Netdisk — see [`数据.txt`](../../../../../D:/个人/Graduation%20project/数据.txt) which contains the original share link.

2. (镜像) Some Chinese open-source communities mirror a 25-class subset under similar naming conventions; for the 245-class version, search `垃圾分类数据集 245类` on CSDN / GitHub.

3. (Self-collect) Use `src/utils/image_crawler.py` as a starting point to scrape
   additional images yourself.

---

## Expected directory layout

After download / preparation, your directory should look like this:

```
data/
├── 八宝粥/
│   ├── 八宝粥_0.jpg
│   ├── 八宝粥_1.jpg
│   └── ...
├── 一次性杯子/
│   ├── image_0.jpg
│   └── ...
├── 不锈钢制品/
├── ...
└── 血压计/
    └── ...
```

Once this is in place, run:

```bash
python src/training/train_mobilenet_pytorch.py --data_dir ./data --epochs 30
```

---

## License & ethics

- The dataset is composed of everyday objects; ensure you have the right to use it for your purposes.
- Do not redistribute the raw dataset in this repository.
- If you use this code in academic work, cite both the dataset provider and this repo.

---

## Notes

- Image input size used in this project: **224 × 224**, RGB.
- Original images are diverse (smartphone photos and crawled web images), so moderate **augmentation** (RandomFlip / RandomRotation / RandomZoom / RandomContrast in `train_mobilenet_*.py`) helps reduce over-fitting.
