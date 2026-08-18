import torch
import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
from time import time
import os

from models.mobilenet_pytorch import create_mobilenet
from utils.data_utils_pytorch import create_data_loaders

def train(data_dir, epochs=30, batch_size=64, learning_rate=0.001):
    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f'Using device: {device}')

    # 加载数据
    train_loader, val_loader, class_names = create_data_loaders(
        data_dir=data_dir,
        batch_size=batch_size
    )
    print(f'Number of classes: {len(class_names)}')

    # 创建模型
    model = create_mobilenet(num_classes=len(class_names))
    model = model.to(device)

    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    # 设置学习率衰减策略，与原版本保持一致
    initial_learning_rate = 0.001
    decay_steps = 1000
    decay_rate = 0.9
    def lr_lambda(step):
        return decay_rate ** (step / decay_steps)
    
    optimizer = optim.Adam(model.parameters(), lr=initial_learning_rate)
    scheduler = optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)

    # 记录训练历史
    history = {
        'train_loss': [],
        'train_acc': [],
        'val_loss': [],
        'val_acc': []
    }

    # 早停机制
    best_val_acc = 0.0
    patience = 5
    no_improve_epochs = 0
    
    # 训练循环
    for epoch in range(epochs):
        print(f'Epoch {epoch+1}/{epochs}')
        start_time = time()

        # 训练阶段
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0

        for batch_idx, (inputs, labels) in enumerate(train_loader):
            inputs, labels = inputs.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            train_loss += loss.item()
            _, predicted = outputs.max(1)
            train_total += labels.size(0)
            train_correct += predicted.eq(labels).sum().item()
            
            # 显示训练进度
            progress = (batch_idx + 1) / len(train_loader) * 100
            print(f'\rEpoch {epoch+1}/{epochs} [{batch_idx+1}/{len(train_loader)}] Training Progress: {progress:.1f}%', end='')

        train_loss = train_loss / len(train_loader)
        train_acc = 100. * train_correct / train_total

        # 验证阶段
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for inputs, labels in val_loader:
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                loss = criterion(outputs, labels)

                val_loss += loss.item()
                _, predicted = outputs.max(1)
                val_total += labels.size(0)
                val_correct += predicted.eq(labels).sum().item()

        val_loss = val_loss / len(val_loader)
        val_acc = 100. * val_correct / val_total

        # 更新学习率
        scheduler.step()

        # 记录历史
        history['train_loss'].append(train_loss)
        history['train_acc'].append(train_acc)
        history['val_loss'].append(val_loss)
        history['val_acc'].append(val_acc)

        print(f'Time: {time() - start_time:.2f}s')
        print(f'Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%')
        print(f'Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.2f}%')
        
        # 早停检查
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            no_improve_epochs = 0
            # 保存最佳模型
            torch.save(model.state_dict(), 'models/mobilenet_pytorch_best.pth')
        else:
            no_improve_epochs += 1
            
        if no_improve_epochs >= patience:
            print(f'Early stopping at epoch {epoch+1}')
            break

    # 保存模型
    torch.save(model.state_dict(), 'models/mobilenet_pytorch_epoch30.pth')

    # 绘制训练过程曲线
    plt.figure(figsize=(8, 8))
    plt.subplot(2, 1, 1)
    plt.plot(history['train_acc'], label='Training Accuracy')
    plt.plot(history['val_acc'], label='Validation Accuracy')
    plt.legend(loc='lower right')
    plt.ylabel('Accuracy')
    plt.ylim([0, 1])
    plt.title('Training and Validation Accuracy')

    plt.subplot(2, 1, 2)
    plt.plot(history['train_loss'], label='Training Loss')
    plt.plot(history['val_loss'], label='Validation Loss')
    plt.legend(loc='upper right')
    plt.ylabel('Cross Entropy')
    plt.title('Training and Validation Loss')
    plt.xlabel('epoch')
    plt.savefig('results/results_mobilenet_pytorch_epoch30.png', dpi=100)

if __name__ == '__main__':
    train('D:/data/trash_jpg/trash_jpg')