# edgeai-trash-classifier · Agent guide

端侧垃圾分类 · Edge classification

- 入口 `src/training/train_mobilenet_pytorch.py`。Windows 运行 `tools\start.cmd`，创建 .venv、安装依赖并检查冲突，不自动训练或调用外部服务。
- 验收要求为以下内容。检查类别顺序、训练入口及移动端导出结果，训练数据留在本地。
- 新文档放 docs/，开发工具放 tools/。保留既有路径与上游署名。禁止提交凭据、个人数据、虚拟环境和构建产物。

## 版本与交接

1. 核对 origin、工作树和 HEAD。先执行 `git fetch origin --prune`，从 `origin/main` 创建独立分支，如 `fix/short-name`。遇到本地改动先停下核对。
2. 使用 Conventional Commits，例如 `fix: handle missing input`。逐文件暂存，检查 `git diff --cached --check` 和内容。运行对应测试并记录命令、结果和未覆盖项。
3. 检查现有 hooks，确认无冲突后执行 `git config --local core.hooksPath .githooks`。只允许同名工作分支快进推送。禁止绕过钩子、强推、删除远端引用及直推默认分支。
4. PR 写明范围、测试、风险和回滚方式。通过检查和人工复核后再合并。发布需单独批准，按 SemVer 区分修复、兼容新增、破坏性变更，仅从已验证的默认分支打不可变 vX.Y.Z 标签。
5. 交接记录负责人、分支、完整 SHA、测试证据、阻塞和下一步。不得把本机路径或私有项目清单提交到公开仓库。
