# 对齐模型本地安装指南

对齐模型用于提供精确的词级时间戳。本指南说明如何手动下载并配置这些模型。

## 目录结构

对齐模型应该按以下结构组织：

```
models/
└── align/
    ├── zh/              # 中文对齐模型
    │   ├── model.pt     # PyTorch 模型文件
    │   ├── config.json  # 模型配置
    │   ├── preprocessor_config.json
    │   ├── tokenizer_config.json
    │   └── vocab.json   # 词表
    ├── en/              # 英文对齐模型
    │   ├── pytorch_model.bin
    │   ├── config.json
    │   ├── preprocessor_config.json
    │   ├── tokenizer_config.json
    │   └── vocab.json
    └── [其他语言代码]/
```

## 语言代码映射

| 语言 | 代码 | 推荐模型 |
|------|------|----------|
| 中文 | zh | jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn |
| 英文 | en | WAV2VEC2_ASR_BASE_960H |
| 日文 | ja | jonatasgrosman/wav2vec2-large-xlsr-53-japanese |
| 韩文 | ko | kresnik/wav2vec2-large-xlsr-korean |
| 法文 | fr | jonatasgrosman/wav2vec2-large-xlsr-53-french |
| 德文 | de | jonatasgrosman/wav2vec2-large-xlsr-53-german |
| 西班牙文 | es | jonatasgrosman/wav2vec2-large-xlsr-53-spanish |
| 俄文 | ru | jonatasgrosman/wav2vec2-large-xlsr-53-russian |
| 阿拉伯文 | ar | jonatasgrosman/wav2vec2-large-xlsr-53-arabic |

## 下载方法

### 方法一：使用 huggingface-cli（推荐）

```bash
# 安装 huggingface_hub
pip install huggingface-hub

# 下载中文模型
huggingface-cli download jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn \
  --local-dir models/align/zh \
  --local-dir-use-symlinks False

# 下载英文模型
huggingface-cli download facebook/wav2vec2-base-960h \
  --local-dir models/align/en \
  --local-dir-use-symlinks False
```

### 方法二：使用 Python 脚本

创建 `download_align_models.py`：

```python
from huggingface_hub import snapshot_download

# 下载中文模型
snapshot_download(
    repo_id="jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn",
    local_dir="models/align/zh",
    local_dir_use_symlinks=False
)

# 下载英文模型
snapshot_download(
    repo_id="facebook/wav2vec2-base-960h",
    local_dir="models/align/en",
    local_dir_use_symlinks=False
)
```

运行：
```bash
python download_align_models.py
```

### 方法三：手动从 HuggingFace 下载

1. 访问模型页面，例如：
   - 中文: https://huggingface.co/jonatasgrosman/wav2vec2-large-xlsr-53-chinese-zh-cn
   - 英文: https://huggingface.co/facebook/wav2vec2-base-960h

2. 点击 "Files and versions" 标签

3. 下载以下文件到对应的语言目录（如 `models/align/zh/`）：
   - `pytorch_model.bin` 或 `model.safetensors`
   - `config.json`
   - `preprocessor_config.json`
   - `tokenizer_config.json`
   - `vocab.json`
   - `special_tokens_map.json`

## 验证安装

运行验证脚本：

```bash
python verify_align_models.py
```

或手动测试：

```python
import os
import whisperx

# 检查模型目录
align_dir = "models/align"
languages = ["zh", "en"]

for lang in languages:
    lang_dir = os.path.join(align_dir, lang)
    if os.path.exists(lang_dir):
        files = os.listdir(lang_dir)
        print(f"✓ {lang}: {len(files)} files")
        # 检查必需文件
        required = ["config.json", "vocab.json"]
        for f in required:
            if f in files:
                print(f"  ✓ {f}")
            else:
                print(f"  ✗ {f} 缺失")
    else:
        print(f"✗ {lang}: 目录不存在")
```

## 在线自动下载（可选）

如果您的环境可以访问 HuggingFace，WhisperX 可以在首次使用时自动下载对齐模型。这些模型会缓存到 `models/align/` 目录。

配置方法：
1. 确保有稳定的网络连接
2. 在前端勾选"词级时间戳"选项
3. 首次使用会自动下载（约 360MB）

## 常见问题

### Q1: 下载速度慢或失败
**A:** 配置代理或使用镜像：
```bash
# 使用代理
export HF_ENDPOINT=https://hf-mirror.com

# 或
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port
```

### Q2: 模型文件已下载，但服务仍尝试联网
**A:** 检查目录结构是否正确，文件名是否匹配。运行 `verify_align_models.py` 验证。

### Q3: 哪些模型文件是必需的？
**A:** 至少需要：
- `config.json` - 模型配置
- `vocab.json` - 词表
- `pytorch_model.bin` 或 `model.safetensors` - 模型权重

### Q4: 如何完全禁用对齐功能？
**A:** 在前端不勾选"词级时间戳"选项，或 API 调用时设置 `word_timestamps=false`

## 模型大小参考

| 语言 | 模型大小 | 推荐内存 |
|------|---------|---------|
| 中文 | ~360 MB | 2 GB |
| 英文 | ~360 MB | 2 GB |
| 其他 | ~360 MB | 2 GB |

## 技术细节

### WhisperX 如何加载对齐模型

1. 检查 `models/align/{language_code}/` 目录
2. 如果存在本地模型，从本地加载
3. 如果不存在，尝试从 HuggingFace 下载
4. 缓存到 `models/align/` 供后续使用

### 支持的模型格式

- PyTorch: `pytorch_model.bin`, `model.pt`
- SafeTensors: `model.safetensors`
- Transformers: 标准 HuggingFace 模型结构

## 获取帮助

如果遇到问题：
1. 检查目录结构是否正确
2. 运行 `verify_align_models.py`
3. 查看日志文件 `logs/whisperx.log`
4. 参考 `TROUBLESHOOTING.md`
