# ⚡ 快速启动指南

WhisperX API 服务 - 支持音频转录和视频转字幕！

## 📥 首次使用（只需执行一次）

### 1️⃣ 安装依赖
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

# 安装依赖
pip install -r requirements.txt
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install git+https://github.com/m-bain/whisperx.git
```

### 2️⃣ 下载模型
```bash
python download_models.py --model large-v2
```

### 3️⃣ 配置环境
```bash
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac
```

## 🚀 日常启动（选择一种方式）

### Windows

| 命令 | 用途 | 特性 |
|------|------|------|
| `start.bat` | 生产模式 | 稳定运行 |
| `start_dev.bat` | 开发模式 | 自动重载 |

### Linux/Mac

| 命令 | 用途 | 特性 |
|------|------|------|
| `./start.sh` | 生产模式 | 稳定运行 |
| `./start_dev.sh` | 开发模式 | 自动重载 |

## 🌐 访问地址

| 服务 | 地址 |
|------|------|
| Web 界面 | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |
| 健康检查 | http://localhost:8000/health |

## 📱 局域网访问

其他设备通过以下地址访问：
```
http://[你的IP地址]:8000
```

查看 IP：
- Windows: `ipconfig`
- Linux/Mac: `ifconfig`

## 🎯 常用操作

### 停止服务
```
按 Ctrl + C
```

### 测试 API

**音频转录：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@audio.mp3" \
  -F "model=large-v2" \
  -F "response_format=verbose_json"
```

**视频转字幕：**
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "response_format=srt" \
  -o video.srt
```

**批量处理：**
```bash
python batch_video_to_subtitle.py
```

### 检查服务状态
```bash
curl http://localhost:8000/health
```

## 🔧 问题排查

### 模型未找到
```bash
python download_models.py --model large-v2
```

### 端口被占用
修改 `.env` 中的 `PORT` 配置

### 虚拟环境未找到
```bash
python -m venv venv
```

## 📚 详细文档

- [README.md](README.md) - 完整使用文档
- [VIDEO_SUBTITLE_GUIDE.md](VIDEO_SUBTITLE_GUIDE.md) - 视频转字幕指南 🎬
- [STARTUP_GUIDE.md](STARTUP_GUIDE.md) - 启动脚本详解
- [MODEL_SETUP.md](MODEL_SETUP.md) - 模型配置指南
- [models/README.md](models/README.md) - 模型下载说明

## 💡 提示

- 首次启动需要加载模型（10-30秒）
- 推荐使用 GPU 获得更好性能
- 开发模式修改代码会自动重启
- 生产环境建议使用 `start.bat` 或 `start.sh`

---

**就这么简单！** 🎉 现在开始使用 WhisperX API 服务吧！
