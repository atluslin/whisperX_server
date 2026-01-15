# WhisperX API Service

OpenAI兼容的Whisper API服务，基于WhisperX提供词级时间戳和说话人分离功能。

## 功能特性

- ✅ OpenAI Whisper API兼容的 `/v1/audio/transcriptions` 端点
- ✅ 使用WhisperX的词级精确时间戳对齐（可选，需联网）
- ✅ 基于pyannote.audio的说话人分离识别（可选，需联网）
- ✅ 多种输出格式 (JSON, text, SRT, VTT, verbose JSON)
- ✅ 多语言支持及自动检测
- ✅ **视频转字幕** - 自动提取视频音频并生成字幕文件
- ✅ 支持多种视频格式 (MP4, AVI, MOV, MKV, WebM 等)
- ✅ **智能断句** - 可设置字幕每句长度，在标点符号处智能分段
- ✅ **繁简转换** - 自动将繁体中文转为简体（可选）
- ✅ **标点恢复** - 自动添加缺失的标点符号（可选）
- ✅ 简洁的Web界面用于测试
- ✅ 异步处理提供更好的性能
- ✅ **完全离线使用** - 基本转录功能无需联网

## 离线使用说明

### 完全离线模式（推荐）

如果您的环境无法访问 HuggingFace 或需要完全离线使用：

1. **只使用基本转录功能**：不勾选"词级时间戳"和"说话人识别"选项
2. **只需下载 Whisper 模型**：使用 `download_models.py` 下载到本地 `models/` 目录
3. **无需 HuggingFace token**：基本转录不需要联网

### 需要联网的功能

以下功能需要从 HuggingFace 下载额外模型，首次使用时需要联网：

- **词级时间戳**：需要下载 Wav2Vec2 对齐模型（约 360MB）
- **说话人识别**：需要下载 pyannote.audio 模型（需要 HuggingFace token）

### 示例

**完全离线转录：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "word_timestamps=false" \
  -F "enable_diarization=false"
```

**带词级时间戳（需联网）：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "word_timestamps=true"
```

## 系统要求

- Python 3.10 或更高版本
- 支持CUDA的GPU（推荐）或 CPU
- 系统已安装 FFmpeg
- HuggingFace 账号和 token（**仅**用于说话人识别功能，基本转录不需要）

## 快速开始

### 1. 安装 FFmpeg

**Windows:**
```bash
# 从 https://ffmpeg.org/download.html 下载
# 添加到系统 PATH
```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### 2. 克隆和设置

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装基础依赖
pip install fastapi uvicorn[standard] python-multipart pydantic pydantic-settings python-dotenv
pip install librosa soundfile pydub ffmpeg-python transformers phonemizer pyannote.audio

# 安装 PyTorch (GPU版本 - 推荐)
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118

# 如果只使用CPU:
# pip install torch torchaudio

# 安装 WhisperX
pip install git+https://github.com/m-bain/whisperx.git
```

或者使用 requirements.txt:
```bash
pip install -r requirements.txt
# 注意: torch 需要单独安装以选择正确的版本(CPU/GPU)
```

### 3. 下载模型 (CTranslate2 格式)

**重要：**
- 服务需要本地模型文件，不会自动下载
- WhisperX 使用 **faster-whisper**，需要 **CTranslate2 格式**模型
- 不支持 openai-whisper 的 PyTorch (.pt) 格式！

#### 方法一：使用 huggingface-cli（推荐）

```bash
# 安装下载工具
pip install huggingface-hub

# 下载 large-v3 (CTranslate2 格式)
huggingface-cli download Systran/faster-whisper-large-v3 \
  --local-dir models/large-v3 \
  --local-dir-use-symlinks False

# Windows 用户使用反斜杠:
huggingface-cli download Systran/faster-whisper-large-v3 ^
  --local-dir models\large-v3 ^
  --local-dir-use-symlinks False
```

其他可用模型：
```bash
# large-v2
huggingface-cli download Systran/faster-whisper-large-v2 \
  --local-dir models/large-v2 --local-dir-use-symlinks False

# medium (推荐：平衡选择)
huggingface-cli download Systran/faster-whisper-medium \
  --local-dir models/medium --local-dir-use-symlinks False

# small (快速)
huggingface-cli download Systran/faster-whisper-small \
  --local-dir models/small --local-dir-use-symlinks False
```

#### 方法二：验证模型

下载完成后，运行验证脚本：

```bash
# Windows
verify_whisper_models.bat

# Linux/Mac
python verify_whisper_models.py
```

#### 详细说明

详见 `models/WHISPER_MODELS_GUIDE.md` 获取完整下载说明。

**模型下载地址（必须从 Systran）：**
- ✓ https://huggingface.co/Systran/faster-whisper-large-v3
- ✓ https://huggingface.co/Systran/faster-whisper-large-v2
- ✓ https://huggingface.co/Systran/faster-whisper-medium
- ❌ ~~https://huggingface.co/openai/whisper-large-v3~~ (PyTorch 格式，不兼容)

### 4. 配置环境

```bash
# 复制示例环境文件
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# 编辑 .env 文件
# 1. 如果使用说话人分离，需要设置 HuggingFace token
#    获取 token: https://huggingface.co/settings/tokens
#    接受模型条款: https://huggingface.co/pyannote/speaker-diarization-3.1
# 2. 设置设备类型 (cuda 或 cpu)
```

### 5. 运行服务

#### 方法一：使用启动脚本（推荐）

**Windows:**
```cmd
# 生产模式
start.bat

# 开发模式（自动重载）
start_dev.bat
```

**Linux/Mac:**
```bash
# 生产模式
./start.sh

# 开发模式（自动重载）
./start_dev.sh
```

启动脚本会自动：
- ✅ 检查虚拟环境
- ✅ 检查模型文件
- ✅ 检查配置文件
- ✅ 监听 0.0.0.0:8000（支持局域网访问）

#### 方法二：手动启动

```bash
# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 开发模式（自动重载）
python -m backend.main

# 或使用 uvicorn
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 生产模式
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 2
```

详细说明请查看 [STARTUP_GUIDE.md](STARTUP_GUIDE.md)

### 6. 访问服务

- **Web 界面**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

**局域网访问**（其他设备）：
- `http://[你的IP地址]:8000`

## API 使用方法

### 基础转录

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "response_format=json"
```

### 指定语言

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "language=zh" \
  -F "response_format=verbose_json"
```

### 使用说话人分离

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "response_format=verbose_json" \
  -F "enable_diarization=true" \
  -F "min_speakers=2" \
  -F "max_speakers=4"
```

### 视频转字幕

**生成 SRT 字幕：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "language=zh" \
  -F "response_format=srt" \
  -o video.srt
```

**生成 VTT 字幕：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "response_format=vtt" \
  -o video.vtt
```

**支持的视频格式：** MP4, AVI, MOV, MKV, FLV, WebM 等

详细说明请查看 [VIDEO_SUBTITLE_GUIDE.md](VIDEO_SUBTITLE_GUIDE.md)

### 智能断句（设置字幕长度）

**每句最多 25 个字：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v3" \
  -F "response_format=srt" \
  -F "max_segment_length=25" \
  -o video.srt
```

**说明：**
- `max_segment_length`: 每段字幕最大字符数
- 系统会在标点符号或空格处智能断句
- 适用于所有输出格式（SRT, VTT, JSON）
- 建议值：中文 20-30，英文 40-60

### 中文优化（繁简转换 + 标点恢复）

**启用所有中文优化：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v3" \
  -F "language=zh" \
  -F "force_simplified=true" \
  -F "add_punctuation=true" \
  -F "max_segment_length=25" \
  -F "response_format=srt" \
  -o output.srt
```

**说明：**
- `force_simplified`: 自动将繁体中文转为简体（默认: true）
- `add_punctuation`: 自动添加缺失的标点符号（默认: true）
- 需要安装 opencc: `pip install opencc-python-reimplemented`
- 或运行: `install_opencc.bat` (Windows) / `./install_opencc.sh` (Linux)

### Python 客户端示例

```python
import requests

url = "http://localhost:8000/v1/audio/transcriptions"

with open("audio.mp3", "rb") as f:
    files = {"file": f}
    data = {
        "model": "large-v2",
        "language": "zh",
        "response_format": "verbose_json",
        "enable_diarization": "true",
        "word_timestamps": "true"
    }
    response = requests.post(url, files=files, data=data)
    result = response.json()
    print(result["text"])
```

## API 参数说明

### 必需参数

- `file`: 音频或视频文件
  - **音频格式**: mp3, wav, m4a, flac, ogg, aac, wma
  - **视频格式**: mp4, avi, mov, mkv, flv, wmv, webm（自动提取音频）
- `model`: 模型名称 (large-v2, large-v3, medium, small, base)

### 可选参数（OpenAI兼容）

- `language`: ISO-639-1语言代码 (zh, en, es等)，留空则自动检测
- `prompt`: 提示文本，提供上下文以改善转录
- `response_format`: 输出格式
  - `json`: 简单JSON，仅返回文本
  - `verbose_json`: 详细JSON，包含时间戳和元数据
  - `text`: 纯文本
  - `srt`: SRT字幕格式
  - `vtt`: WebVTT字幕格式
- `temperature`: 采样温度 (0-1)，默认0

### WhisperX 扩展参数

- `enable_diarization`: 启用说话人分离 (true/false)
- `min_speakers`: 最少说话人数量
- `max_speakers`: 最多说话人数量
- `word_timestamps`: 返回词级时间戳 (true/false)，默认 false
- `batch_size`: 批处理大小 (1-32)，默认 16
- `max_segment_length`: 每段最大字符数，用于智能断句。留空表示不限制
  - 中文建议: 20-30
  - 英文建议: 40-60
  - 在标点符号或空格处智能分段
- `force_simplified`: 繁体转简体 (true/false)，默认 true
  - 需安装: `pip install opencc-python-reimplemented`
- `add_punctuation`: 自动添加标点 (true/false)，默认 true
  - 基于规则自动添加缺失的标点符号

## 响应格式示例

### JSON (简单)
```json
{
  "text": "这是转录的文本内容"
}
```

### Verbose JSON (详细)
```json
{
  "text": "完整的转录文本",
  "task": "transcribe",
  "language": "zh",
  "duration": 123.45,
  "segments": [
    {
      "start": 0.0,
      "end": 5.2,
      "text": "这是第一句话",
      "words": [
        {
          "word": "这是",
          "start": 0.0,
          "end": 0.5,
          "score": 0.95,
          "speaker": "SPEAKER_00"
        }
      ],
      "speaker": "SPEAKER_00"
    }
  ],
  "speakers": [
    {
      "id": "SPEAKER_00",
      "duration": 45.2
    }
  ]
}
```

## 配置说明

### 环境变量 (.env)

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `WHISPERX_DEVICE` | 设备类型 (cuda/cpu) | cuda |
| `WHISPERX_COMPUTE_TYPE` | 计算精度 (float16/int8/float32) | float16 |
| `WHISPERX_DEFAULT_MODEL` | 默认模型 | large-v2 |
| `WHISPERX_BATCH_SIZE` | 批处理大小 | 16 |
| `ENABLE_DIARIZATION` | 启用说话人分离 | False |
| `HF_TOKEN` | HuggingFace Token | - |
| `MAX_FILE_SIZE` | 最大文件大小(字节) | 26214400 (25MB) |
| `HOST` | 服务器地址 | 0.0.0.0 |
| `PORT` | 服务器端口 | 8000 |
| `LOG_LEVEL` | 日志级别 | INFO |

### 模型选择

| 模型 | 参数量 | 相对速度 | 精确度 | GPU内存 |
|------|--------|----------|--------|---------|
| large-v3 | 1550M | 1x | 最高 | ~10GB |
| large-v2 | 1550M | 1x | 最高 | ~10GB |
| medium | 769M | ~2x | 高 | ~5GB |
| small | 244M | ~6x | 中等 | ~2GB |
| base | 74M | ~16x | 较低 | ~1GB |

## 性能优化建议

### GPU 使用
- 使用 GPU 可获得约 70x 实时速度（large-v2模型）
- 设置 `WHISPERX_DEVICE=cuda`
- 使用 `float16` 计算类型可节省内存并提速

### CPU 使用
- 设置 `WHISPERX_DEVICE=cpu`
- 使用 `int8` 计算类型
- 考虑使用较小的模型（medium, small, base）
- 处理速度约为 GPU 的 1/10

### 批处理大小
- 增大 `batch_size` 可提高吞吐量，但需要更多内存
- GPU 内存不足时减小此值
- 推荐值：16-32（GPU），4-8（CPU）

## 故障排除

### 问题：模型未找到
```
FileNotFoundError: Model 'large-v2' not found in models
```
**解决方案：**
- 确认已下载模型到 `models/` 目录
- 运行 `python download_models.py` 下载模型
- 检查 `models/` 目录下是否有对应的模型文件夹
- 查看 `models/README.md` 获取详细下载说明

### 问题：找不到 FFmpeg
```bash
# 确认 FFmpeg 已安装
ffmpeg -version

# Windows: 将 FFmpeg bin 目录添加到 PATH
# Linux/Mac: 重新安装 ffmpeg
```

### 问题：CUDA 内存不足
- 减小 `WHISPERX_BATCH_SIZE`
- 使用较小的模型（下载 medium 或 small）
- 设置 `WHISPERX_COMPUTE_TYPE=int8`

### 问题：说话人分离失败
- 确认已设置有效的 `HF_TOKEN`
- 在 HuggingFace 上接受 pyannote 模型使用条款
- 确认网络可以访问 HuggingFace

### 问题：音频文件格式不支持
- 确认 FFmpeg 已正确安装
- 支持的格式：mp3, wav, m4a, flac, ogg, webm
- 文件大小不超过 25MB

### 问题：模型下载速度慢
- 使用国内镜像：`export HF_ENDPOINT=https://hf-mirror.com`
- 或通过代理下载
- 或从其他渠道获取模型文件后手动放置

## 项目结构

```
whisperX/
├── backend/
│   ├── main.py              # FastAPI 应用入口
│   ├── config.py            # 配置管理
│   ├── models.py            # 数据模型
│   ├── whisperx_service.py  # WhisperX 核心集成
│   ├── api/v1/audio.py      # API 端点
│   └── core/
│       └── audio_processor.py  # 音频处理工具
├── frontend/
│   ├── index.html           # Web 界面
│   └── static/
│       ├── css/styles.css   # 样式
│       └── js/app.js        # 前端逻辑
├── uploads/                 # 临时文件存储
├── models/                  # 模型缓存
├── requirements.txt         # Python 依赖
├── .env                    # 环境配置
└── README.md               # 本文档
```

## OpenAI API 兼容性

本服务实现了 OpenAI Whisper API 的核心功能，可以直接替换 OpenAI API：

```python
# OpenAI 官方客户端
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="dummy")

with open("audio.mp3", "rb") as f:
    transcript = client.audio.transcriptions.create(
        model="large-v2",
        file=f,
        response_format="verbose_json"
    )
```

## 开发和贡献

### 运行测试
```bash
pytest backend/tests/
```

### 代码格式化
```bash
black backend/
```

## 许可证

本项目遵循 MIT 许可证。

## 致谢

- [WhisperX](https://github.com/m-bain/whisperx) - 提供词级对齐和说话人分离
- [OpenAI Whisper](https://github.com/openai/whisper) - 基础语音识别模型
- [pyannote.audio](https://github.com/pyannote/pyannote-audio) - 说话人分离模型
- [FastAPI](https://fastapi.tiangolo.com/) - 现代高性能 Web 框架

## 支持

如有问题或建议，请提交 Issue。
