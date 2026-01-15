# Whisper 模型本地安装指南 (CTranslate2 格式)

本服务**完全禁止从 HuggingFace 下载模型**，所有模型必须手动下载到本地。

⚠️ **重要**: WhisperX 使用 **faster-whisper**，需要 **CTranslate2 格式**的模型，不是 PyTorch 格式！

## 目录结构

Whisper 模型应该按以下结构组织（CTranslate2 格式）：

```
models/
├── large-v3/           # faster-whisper large-v3 (CTranslate2)
│   ├── model.bin       # CTranslate2 模型权重 (必需)
│   ├── config.json     # 模型配置 (必需)
│   ├── vocabulary.txt  # 词表 (必需)
│   └── tokenizer.json  # 分词器 (可选)
├── large-v2/           # faster-whisper large-v2
│   ├── model.bin
│   ├── config.json
│   └── vocabulary.txt
├── medium/             # faster-whisper medium
│   ├── model.bin
│   ├── config.json
│   └── vocabulary.txt
└── align/              # 对齐模型（词级时间戳）
    ├── zh/             # 中文对齐模型
    └── en/             # 英文对齐模型
```

## CTranslate2 vs PyTorch

| 格式 | 文件 | 用途 | 本项目支持 |
|-----|------|------|-----------|
| CTranslate2 | model.bin + config.json | faster-whisper | ✓ 支持 |
| PyTorch | model.pt / pytorch_model.bin | openai-whisper | ✗ 不支持 |

WhisperX 使用 faster-whisper 引擎，比原版 openai-whisper 快 4-10 倍，但必须使用 CTranslate2 格式。

## 支持的模型

| 模型名称 | 参数量 | 英文 WER | 多语言 WER | 大小 | 内存需求 | 推荐用途 |
|---------|--------|----------|-----------|------|---------|---------|
| large-v3 | 1550M | ~8% | ~10% | ~3 GB | 10 GB | 最高精度 |
| large-v2 | 1550M | ~9% | ~11% | ~3 GB | 10 GB | 高精度 |
| medium | 769M | ~10% | ~13% | ~1.5 GB | 5 GB | 平衡 |
| small | 244M | ~12% | ~16% | ~500 MB | 2 GB | 快速 |
| base | 74M | ~15% | ~22% | ~150 MB | 1 GB | 低资源 |

## 下载方法

### ⭐ 方法一：从 HuggingFace 下载 CTranslate2 格式（推荐）

```bash
# 激活虚拟环境
cd E:\ai\whisper服务\whisperX  # Windows
# cd /path/to/whisperX  # Linux
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux

# 安装 huggingface-hub
pip install huggingface-hub

# 下载 large-v3 (CTranslate2 格式)
huggingface-cli download Systran/faster-whisper-large-v3 \
  --local-dir models/large-v3 \
  --local-dir-use-symlinks False

# 或下载其他模型:
# large-v2:
huggingface-cli download Systran/faster-whisper-large-v2 \
  --local-dir models/large-v2 \
  --local-dir-use-symlinks False

# medium:
huggingface-cli download Systran/faster-whisper-medium \
  --local-dir models/medium \
  --local-dir-use-symlinks False

# small:
huggingface-cli download Systran/faster-whisper-small \
  --local-dir models/small \
  --local-dir-use-symlinks False
```

**Windows 完整命令:**
```cmd
cd E:\ai\whisper服务\whisperX
call venv\Scripts\activate
pip install huggingface-hub
huggingface-cli download Systran/faster-whisper-large-v3 --local-dir models\large-v3 --local-dir-use-symlinks False
```

### 方法二：使用 Python 脚本下载

创建 `download_ctranslate2_models.py`:

```python
#!/usr/bin/env python3
from huggingface_hub import snapshot_download

# 模型映射
models = {
    "large-v3": "Systran/faster-whisper-large-v3",
    "large-v2": "Systran/faster-whisper-large-v2",
    "medium": "Systran/faster-whisper-medium",
    "small": "Systran/faster-whisper-small",
}

model_name = "large-v3"  # 修改这里选择模型
repo_id = models[model_name]

print(f"Downloading {model_name} (CTranslate2 format)...")
snapshot_download(
    repo_id=repo_id,
    local_dir=f"models/{model_name}",
    local_dir_use_symlinks=False
)
print(f"✓ Downloaded to models/{model_name}")
```

运行：
```bash
python download_ctranslate2_models.py
```

### 方法三：从 HuggingFace 网页手动下载

1. 访问 **faster-whisper** 模型页面（注意是 Systran 不是 openai）：
   - **large-v3**: https://huggingface.co/Systran/faster-whisper-large-v3
   - **large-v2**: https://huggingface.co/Systran/faster-whisper-large-v2
   - **medium**: https://huggingface.co/Systran/faster-whisper-medium
   - **small**: https://huggingface.co/Systran/faster-whisper-small

2. 点击 "Files and versions"

3. 下载以下文件到 `models/<模型名称>/`：
   - **model.bin** (必需，~1-3GB)
   - **config.json** (必需)
   - **vocabulary.txt** 或 **vocabulary.json** (必需)
   - **tokenizer.json** (可选)

### ❌ 不要下载 openai-whisper 的 PyTorch 模型

以下模型**不兼容**本项目：
- ❌ https://huggingface.co/openai/whisper-large-v3 (PyTorch 格式)
- ❌ `openai-whisper` Python 包下载的 `.pt` 文件

必须使用 **Systran/faster-whisper** 的 CTranslate2 格式！

### 方法三：使用下载脚本

创建 `download_whisper.py`:

```python
#!/usr/bin/env python3
import whisper
import os
import shutil

model_name = "large-v3"
print(f"Downloading {model_name}...")

# 下载模型
model = whisper.load_model(model_name)

# 查找缓存目录
cache_dir = os.path.expanduser("~/.cache/whisper")
if os.name == 'nt':  # Windows
    cache_dir = os.path.join(os.environ['USERPROFILE'], '.cache', 'whisper')

model_file = os.path.join(cache_dir, f"{model_name}.pt")

if os.path.exists(model_file):
    # 创建目标目录
    target_dir = f"models/{model_name}"
    os.makedirs(target_dir, exist_ok=True)

    # 复制模型文件
    target_file = os.path.join(target_dir, "model.bin")
    shutil.copy2(model_file, target_file)
    print(f"✓ Model saved to: {target_file}")
else:
    print(f"✗ Model not found in cache: {model_file}")
```

运行：
```bash
python download_whisper.py
```

## 验证安装

创建验证脚本或手动检查：

```bash
# 检查模型目录
dir models         # Windows
ls -la models      # Linux

# 应该看到：
# large-v3/
# large-v2/
# medium/
# 等等
```

检查模型文件：
```bash
dir models\large-v3    # Windows
ls -la models/large-v3 # Linux

# 应该至少看到：
# model.bin 或 model.safetensors (约 3GB for large 模型)
```

## 验证模型可用性

运行服务后，检查日志：

```bash
# 启动服务
start.bat

# 在浏览器中上传音频文件测试
# 或使用 API:
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@test.mp3" \
  -F "model=large-v3"
```

如果模型不存在，会看到错误：
```
Model 'large-v3' not found in models/
Available models: large-v2, medium
```

## 推荐配置

### 高性能服务器（GPU）
- 下载：large-v3 或 large-v2
- 配置：
  ```env
  WHISPERX_DEFAULT_MODEL=large-v3
  WHISPERX_DEVICE=cuda
  WHISPERX_COMPUTE_TYPE=float16
  WHISPERX_BATCH_SIZE=16
  ```

### 普通服务器（CPU）
- 下载：medium 或 small
- 配置：
  ```env
  WHISPERX_DEFAULT_MODEL=medium
  WHISPERX_DEVICE=cpu
  WHISPERX_COMPUTE_TYPE=int8
  WHISPERX_BATCH_SIZE=4
  ```

### 低资源环境
- 下载：small 或 base
- 配置：
  ```env
  WHISPERX_DEFAULT_MODEL=small
  WHISPERX_DEVICE=cpu
  WHISPERX_COMPUTE_TYPE=int8
  WHISPERX_BATCH_SIZE=2
  ```

## 常见问题

### Q1: 下载速度慢
**A:** 使用代理或镜像：
```bash
# HuggingFace 镜像
export HF_ENDPOINT=https://hf-mirror.com

# 或使用代理
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port
```

### Q2: 模型已下载但服务找不到
**A:** 检查目录结构是否正确：
```
models/
  large-v3/
    model.bin    ← 必须在这个位置
```

不是：
```
models/
  large-v3.bin   ← 错误！应该在子目录中
```

### Q3: 模型文件叫什么名字？
**A:** 支持以下名称（任意一个即可）：
- `model.bin`
- `model.pt`
- `pytorch_model.bin`
- `model.safetensors`

### Q4: 需要下载所有模型吗？
**A:** 不需要，只需下载您要使用的模型。推荐至少下载一个：
- 高精度：large-v3 或 large-v2
- 平衡：medium
- 快速：small

### Q5: 如何切换模型？
**A:** 前端界面的"模型"下拉菜单选择，或 API 调用时指定 `model` 参数。

### Q6: 能自动下载吗？
**A:** 本服务完全禁止自动下载，必须手动下载到本地。这样可以：
- ✓ 完全离线使用
- ✓ 避免网络问题
- ✓ 精确控制存储位置
- ✓ 多个项目共享模型

## 模型性能参考

基于 GPU (RTX 3090)，处理 1 小时音频：

| 模型 | 处理时间 | GPU 内存 | 精度 |
|-----|---------|---------|------|
| large-v3 | ~1.5 分钟 | 8 GB | 最高 |
| large-v2 | ~1.5 分钟 | 8 GB | 很高 |
| medium | ~1 分钟 | 5 GB | 高 |
| small | ~45 秒 | 2 GB | 中等 |
| base | ~30 秒 | 1 GB | 基础 |

CPU 处理时间约为 GPU 的 10-20 倍。

## 完整示例

假设您要设置 large-v3 模型：

1. **下载模型**
   ```bash
   python -c "import whisper; whisper.load_model('large-v3')"
   ```

2. **创建目录**
   ```cmd
   mkdir models\large-v3
   ```

3. **复制文件**
   ```cmd
   copy "%USERPROFILE%\.cache\whisper\large-v3.pt" "models\large-v3\model.bin"
   ```

4. **验证**
   ```cmd
   dir models\large-v3
   # 应该看到 model.bin (约 3GB)
   ```

5. **配置服务**
   编辑 `.env`:
   ```env
   WHISPERX_DEFAULT_MODEL=large-v3
   ```

6. **启动服务**
   ```cmd
   start.bat
   ```

7. **测试**
   打开 http://localhost:8000 上传音频测试

## 获取帮助

如果遇到问题：
1. 检查目录结构是否正确
2. 检查模型文件大小是否正常（不是 0 字节）
3. 查看日志文件 `logs/whisperx.log`
4. 参考 `TROUBLESHOOTING.md`
