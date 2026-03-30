# Windows 安装指南

## PyTorch DLL 错误修复

如果遇到 `OSError: [WinError 1114] 动态链接库(DLL)初始化例程失败` 错误，请按以下步骤操作：

### 方法 1: 安装 Visual C++ Redistributable（推荐）

1. 下载并安装 Microsoft Visual C++ Redistributable：
   - 访问: https://aka.ms/vs/17/release/vc_redist.x64.exe
   - 或搜索 "Visual C++ Redistributable latest"

2. 安装完成后重启终端，再次运行程序

### 方法 2: 使用 CPU 版本的 PyTorch

```powershell
# 卸载当前版本
uv pip uninstall torch torchvision torchaudio

# 安装 CPU 版本（如果支持你的 Python 版本）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### 方法 3: 降级 Python 版本

PyTorch 对 Python 3.13 的支持可能不完整，建议使用 Python 3.11 或 3.12：

```powershell
# 使用 uv 创建 Python 3.12 环境
uv venv --python 3.12
.venv\Scripts\activate
uv pip install -r requirements.txt
```

### 方法 4: 手动下载 DLL 文件

如果以上方法都不行，可能需要手动下载缺失的 DLL：

1. 检查错误信息中提到的具体 DLL 文件
2. 从可信来源下载该 DLL
3. 放到 `C:\Windows\System32` 或 PyTorch 的安装目录

## 验证安装

安装完成后，运行以下命令验证：

```powershell
python -c "import torch; print(torch.__version__); print('CUDA available:', torch.cuda.is_available())"
```

应该看到 PyTorch 版本号，不应该有错误。

## 其他常见问题

### PaddleOCR 安装问题

```powershell
# 先安装 paddlepaddle
uv pip install paddlepaddle

# 再安装 paddleocr
uv pip install paddleocr
```

### PyQt6 问题

如果 PyQt6 有问题，可以尝试：

```powershell
uv pip uninstall PyQt6
uv pip install PyQt6
```

## 推荐的 Python 版本

- ✅ Python 3.11 (最稳定)
- ✅ Python 3.12 (推荐)
- ⚠️ Python 3.13 (可能有兼容性问题)

## 完整的安装流程

```powershell
# 1. 创建虚拟环境（使用 Python 3.12）
uv venv --python 3.12

# 2. 激活虚拟环境
.venv\Scripts\activate

# 3. 安装依赖
uv pip install -r requirements.txt

# 4. 验证安装
python test_imports.py

# 5. 运行程序
python main.py
```

## 获取帮助

如果问题仍然存在，请提供：

1. Python 版本: `python --version`
2. PyTorch 版本: `python -c "import torch; print(torch.__version__)"`
3. 完整的错误信息
4. Windows 版本
