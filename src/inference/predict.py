"""Single-image CLI predictor for the garbage classifier.

Usage:
    python -m src.inference.predict \\
        --image path/to/test.jpg \\
        --ckpt  models/mobilenet_pytorch_best.pth \\
        --labels android/app/src/main/assets/trash_classes_245.txt

This script wraps the trained MobileNetV2 + MLP-head checkpoint so the reader
can sanity-check the model without launching the full Android app.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms

import sys
_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))
from models.mobilenet_pytorch import create_mobilenet  # noqa: E402


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--image",  required=True, type=Path)
    p.add_argument("--ckpt",   required=True, type=Path,
                   help="path to mobilenet_pytorch_best.pth")
    p.add_argument("--labels", required=True, type=Path,
                   help="newline-delimited class labels (UTF-8)")
    p.add_argument("--top-k",  type=int, default=5)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    return p.parse_args()


def load_labels(path: Path) -> list[str]:
    return [line.rstrip("\n") for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_transforms() -> transforms.Compose:
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),                                # 0-1
        transforms.Normalize(                                 # ImageNet stats
            mean=[0.485, 0.456, 0.406],
            std =[0.229, 0.224, 0.225],
        ),
    ])


def main():
    args = parse_args()

    labels = load_labels(args.labels)
    num_classes = len(labels)

    model = create_mobilenet(num_classes=num_classes)
    state = torch.load(args.ckpt, map_location=args.device)
    model.load_state_dict(state)
    model.to(args.device).eval()

    img = Image.open(args.image).convert("RGB")
    x = build_transforms()(img).unsqueeze(0).to(args.device)

    with torch.no_grad():
        logits = model(x)
        probs  = F.softmax(logits, dim=1)[0]

    top_probs, top_idx = probs.topk(args.top_k)
    macro_map = {
        "其他垃圾": "Residual (其他)",
        "厨余垃圾": "Kitchen  (厨余)",
        "可回收物": "Recyclable (可回收)",
        "有害垃圾": "Hazardous (有害)",
    }

    print(f"Image: {args.image}")
    print(f"Device: {args.device}")
    print(f"Classes: {num_classes}")
    print()
    print(f"{'rank':>4}  {'prob':>7}  {'class_id':>8}  label")
    print("-" * 70)
    out = []
    for r, (p, idx) in enumerate(zip(top_probs.tolist(), top_idx.tolist())):
        label = labels[idx]
        macro = next((v for k, v in macro_map.items() if label.startswith(k)), "")
        print(f"{r+1:>4}  {p*100:>6.2f}%  {idx:>8}  {label} {('← ' + macro) if macro else ''}")
        out.append({"rank": r+1, "class_id": idx, "label": label, "probability": p})

    out_path = args.image.with_suffix(".pred.json")
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved top-{args.top_k} predictions to: {out_path}")


if __name__ == "__main__":
    main()
