import torch
import torchvision
from torch.utils.mobile_optimizer import optimize_for_mobile
import sys
import os
sys.path.append('.')

try:
    from models.mobilenet_pytorch import create_mobilenet
    print("成功导入mobilenet模型")
except ImportError as e:
    print(f"导入模型失败: {e}")
    sys.exit(1)

# 1. 创建与训练时完全相同结构的模型
print("创建模型...")
model = create_mobilenet(num_classes=245)  # 245种垃圾分类

# 2. 加载训练好的权重
print("加载模型权重...")
weight_path = 'models_save/mobilenet_pytorch_epoch30.pth'
if not os.path.exists(weight_path):
    # 尝试备用路径
    weight_path = 'mobilenet_pytorch_epoch30.pth'
    if not os.path.exists(weight_path):
        print(f"错误: 找不到模型权重文件，请确保 {weight_path} 存在")
        sys.exit(1)

try:
    model.load_state_dict(torch.load(weight_path, map_location=torch.device('cpu')))
    print(f"模型权重加载成功: {weight_path}")
except Exception as e:
    print(f"加载模型权重失败: {e}")
    sys.exit(1)

# 3. 模型进入验证模式（部署时直接推理）
model.eval()

# 4. 定义示例输入 (3通道RGB图像，尺寸224x224)
print("准备模型转换...")
example = torch.rand(1, 3, 224, 224)

# 5. 记录示例输入在模型的所有张量上执行的操作
try:
    # 确保模型在CPU上运行，避免CUDA相关问题
    model = model.to('cpu')
    # 使用torch.jit.trace追踪模型
    traced_script_module = torch.jit.trace(model, example)
    print("模型追踪成功")
except Exception as e:
    print(f"模型追踪失败: {e}")
    sys.exit(1)

# 6. 针对移动端进行优化
try:
    optimized_traced_model = optimize_for_mobile(traced_script_module)
    print("模型优化成功")
except Exception as e:
    print(f"模型优化失败: {e}")
    sys.exit(1)

# 7. 将模型保存在本地
try:
    output_path = "mobilenet_trash.pt"
    optimized_traced_model._save_for_lite_interpreter(output_path)
    print(f"模型成功转换并保存到 {output_path}")
except Exception as e:
    print(f"保存模型失败: {e}")
    sys.exit(1)