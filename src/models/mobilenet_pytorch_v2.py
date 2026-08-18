import torch
import torch.nn as nn
from torchvision.models import mobilenet_v2

def create_mobilenet(num_classes=245):
    # 加载预训练的MobileNetV2模型
    model = mobilenet_v2(pretrained=True)
    
    # 冻结所有基础网络层的参数
    for param in model.features.parameters():
        param.requires_grad = False
    
    # 修改分类器层，使用与原TensorFlow版本相同的结构
    model.classifier = nn.Sequential(
        nn.Linear(model.last_channel, 1024),
        nn.BatchNorm1d(1024),
        nn.ReLU(True),
        nn.Dropout(0.5),
        nn.Linear(1024, 512),
        nn.BatchNorm1d(512),
        nn.ReLU(True),
        nn.Dropout(0.3),
        nn.Linear(512, num_classes),
    )
    
    return model