# 模型下载说明

本目录用于存放 Whisper 模型文件。服务启动时会从这里加载模型，不会自动下载。

## 模型下载方法

### 方法一：使用 Python 脚本下载

在项目根目录创建 `download_models.py`：

```python
import whisperx
import os

# 设置模型保存目录
model_dir = "models"
os.makedirs(model_dir, exist_ok=True)

# 下载需要的模型（选择一个或多个）
models = ["large-v2", "large-v3", "medium", "small", "base"]

for model_name in models:
    print(f"下载模型: {model_name}")
    try:
        model = whisperx.load_model(
            model_name,
            device="cpu",  # 下载时使用CPU即可
            download_root=model_dir
        )
        print(f"✓ {model_name} 下载完成")
        del model  # 释放内存
    except Exception as e:
        print(f"✗ {model_name} 下载失败: {e}")
```

运行脚本：
```bash
python download_models.py
```

### 方法二：使用 Hugging Face CLI

```bash
# 安装 huggingface-cli
pip install huggingface_hub

# 下载模型（以 large-v2 为例）
huggingface-cli download openai/whisper-large-v2 --local-dir models/large-v2
```

### 方法三：手动下载

从以下地址手动下载模型文件：

**Whisper 模型：**
- large-v3: https://huggingface.co/openai/whisper-large-v3
- large-v2: https://huggingface.co/openai/whisper-large-v2
- medium: https://huggingface.co/openai/whisper-medium
- small: https://huggingface.co/openai/whisper-small
- base: https://huggingface.co/openai/whisper-base

下载后放入对应的子目录，例如：
```
models/
├── large-v2/
│   ├── config.json
│   ├── model.bin
│   ├── tokenizer.json
│   └── ...
├── medium/
└── ...
```

## 模型大小和要求

| 模型 | 大小 | GPU内存 | 推荐用途 |
|------|------|---------|----------|
| large-v3 | ~3GB | ~10GB | 最高精度，适合生产环境 |
| large-v2 | ~3GB | ~10GB | 高精度，平衡选择 |
| medium | ~1.5GB | ~5GB | 中等精度，速度较快 |
| small | ~500MB | ~2GB | 快速转录，适合测试 |
| base | ~150MB | ~1GB | 最快速度，精度较低 |

## 对齐模型（Alignment Models）

对齐模型会在首次使用时自动下载到 `models/align/` 目录。

支持的语言包括：
- 中文 (zh)
- 英语 (en)
- 法语 (fr)
- 德语 (de)
- 西班牙语 (es)
- 等 20+ 种语言

如需预先下载，可以使用：

```python
import whisperx
import os

align_model_dir = "models/align"
os.makedirs(align_model_dir, exist_ok=True)

# 下载中文对齐模型
model, metadata = whisperx.load_align_model(
    language_code="zh",
    device="cpu",
    model_dir=align_model_dir
)
print("中文对齐模型下载完成")
```

## 说话人分离模型（Diarization）

说话人分离使用 pyannote.audio 模型，需要 HuggingFace token：

1. 访问 https://huggingface.co/settings/tokens 创建 token
2. 接受模型使用条款: https://huggingface.co/pyannote/speaker-diarization-3.1
3. 在 `.env` 文件中设置 `HF_TOKEN`

模型会在首次使用时自动下载到 HuggingFace 缓存目录（通常是 `~/.cache/huggingface/`）。

## 验证模型

下载完成后，检查目录结构：

```bash
# Windows
dir models /s

# Linux/Mac
find models -type f
```

应该看到类似结构：
```
models/
├── large-v2/
│   ├── config.json
│   ├── model.bin
│   └── ...
├── align/
│   └── (对齐模型，首次使用时自动下载)
└── README.md
```

## 测试模型加载

创建测试脚本 `test_model.py`：

```python
from backend.whisperx_service import WhisperXService
import asyncio

async def test():
    service = WhisperXService(device="cpu", model_dir="models")
    try:
        await service.load_model("large-v2")
        print("✓ 模型加载成功！")
    except FileNotFoundError as e:
        print(f"✗ 模型未找到: {e}")
    except Exception as e:
        print(f"✗ 加载失败: {e}")

asyncio.run(test())
```

运行测试：
```bash
python test_model.py
```

## 常见问题

### Q: 模型下载很慢怎么办？
A: 可以使用国内镜像或设置代理：
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Q: 需要下载所有模型吗？
A: 不需要，根据需求下载即可。推荐至少下载 `large-v2` 或 `medium`。

### Q: 模型可以放在其他位置吗？
A: 可以，在 `.env` 文件中修改 `MODEL_CACHE_DIR` 配置。

### Q: 如何删除不需要的模型？
A: 直接删除对应的子目录即可，例如删除 `models/small/`。
