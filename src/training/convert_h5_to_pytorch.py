import torch
import torch.nn as nn
from tensorflow import keras
import numpy as np
from torchvision.models import mobilenet_v2
from models.mobilenet_pytorch import create_mobilenet
from train_mobilenet import model_load

# 1. 加载与.h5文件结构完全一致的Keras模型
keras_model_path = 'mobilenet_245_epoch30-1.h5'  # 根据实际文件名修改
keras_model = model_load(class_num=245)
keras_model.load_weights(keras_model_path)
print('Keras模型结构与权重加载成功')

# 2. 创建PyTorch模型结构
num_classes = 245  # 根据实际类别数修改
pytorch_model = create_mobilenet(num_classes=num_classes)
print('PyTorch模型结构创建成功')

# 3. 获取Keras模型的权重
keras_weights = keras_model.get_weights()
print(f'Keras权重数量: {len(keras_weights)}')

# 4. 获取PyTorch模型的权重字典
pytorch_state_dict = pytorch_model.state_dict()
print(f'PyTorch权重数量: {len(pytorch_state_dict)}')

# 5. 权重映射（需根据模型结构手动调整映射关系）
pt_keys = list(pytorch_state_dict.keys())
pt_weights = {}

keras_idx = 0
for pt_key in pt_keys:
    pt_shape = pytorch_state_dict[pt_key].shape
    if keras_idx >= len(keras_weights):
        print(f'Keras权重不足，跳过{pt_key}')
        continue
    k_weight = keras_weights[keras_idx]
    k_weight = np.array(k_weight)
    try:
        # Handle convolutional weights (4D)
        if len(pt_shape) == 4:
            if k_weight.ndim == 4 and k_weight.shape == pt_shape[::-1]:
                k_weight = k_weight.transpose(3, 2, 0, 1)
            elif k_weight.ndim == 4 and k_weight.shape[0] == pt_shape[1] and k_weight.shape[3] == pt_shape[0]:
                k_weight = k_weight.transpose(3, 2, 0, 1)
            else:
                print(f'形状不匹配: {pt_key} {pt_shape} vs {k_weight.shape}')
                keras_idx += 1
                continue
        # Handle linear layer weights (2D)
        elif len(pt_shape) == 2:
            if k_weight.shape == pt_shape[::-1]:
                k_weight = k_weight.T
            elif k_weight.shape[0] == pt_shape[1] and k_weight.shape[1] == pt_shape[0]:
                k_weight = k_weight.T
            else:
                print(f'形状不匹配: {pt_key} {pt_shape} vs {k_weight.shape}')
                keras_idx += 1
                continue
        # Handle bias terms (1D)
        elif len(pt_shape) == 1:
            if k_weight.shape != pt_shape:
                print(f'形状不匹配: {pt_key} {pt_shape} vs {k_weight.shape}')
                keras_idx += 1
                continue
        else:
            print(f'形状不匹配: {pt_key} {pt_shape} vs {k_weight.shape}')
            keras_idx += 1
            continue
        k_weight_torch = torch.tensor(k_weight, dtype=pytorch_state_dict[pt_key].dtype)
        if k_weight_torch.shape == pt_shape:
            pt_weights[pt_key] = k_weight_torch
            print(f'映射: {pt_key} <- keras_weights[{keras_idx}]')
        else:
            print(f'形状不匹配: {pt_key} {pt_shape} vs {k_weight_torch.shape}')
        keras_idx += 1
    except Exception as e:
        print(f'权重转换失败: {pt_key}, 错误: {e}')
        keras_idx += 1

# 6. 更新PyTorch模型权重
pytorch_state_dict.update(pt_weights)
pytorch_model.load_state_dict(pytorch_state_dict, strict=False)
print('PyTorch模型权重已更新')

# 7. 保存为.pt文件
torch.save(pytorch_model.state_dict(), 'mobilenet_from_h5.pt')
print('PyTorch权重已保存为 mobilenet_from_h5.pt')