# 视频转字幕功能指南

WhisperX API 服务现在支持从视频文件自动提取音频并生成字幕！

## ✨ 功能特性

- 🎬 **支持多种视频格式**：MP4, AVI, MOV, MKV, FLV, WebM 等
- 🎵 **自动音频提取**：使用 FFmpeg 自动从视频中提取音频轨道
- 📝 **多种字幕格式**：SRT, VTT, JSON 等
- ⏱️ **精确时间戳**：词级精确时间对齐
- 🗣️ **说话人识别**：支持多说话人分离（可选）
- 🌍 **多语言支持**：自动检测或手动指定语言

## 🎥 支持的视频格式

### 常见格式
- **MP4** - 最常用，推荐
- **AVI** - 传统格式
- **MOV** - Apple 格式
- **MKV** - 高质量容器
- **WebM** - Web 视频

### 其他支持格式
- FLV, WMV, M4V, MPG, MPEG, 3GP, TS

## 🚀 使用方法

### 方法一：Web 界面（推荐）

1. 访问 http://localhost:8000
2. 点击"选择音频或视频文件"
3. 上传视频文件（会显示"视频 - 将提取音频"）
4. 配置参数：
   - 选择模型（推荐 large-v2）
   - 选择响应格式：
     - **SRT** - 标准字幕格式
     - **VTT** - WebVTT 字幕
     - **Verbose JSON** - 带时间戳的详细信息
5. 点击"开始转录"
6. 等待处理完成，下载字幕文件

### 方法二：API 调用

#### 生成 SRT 字幕

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "response_format=srt" \
  -o video.srt
```

#### 生成 VTT 字幕

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "response_format=vtt" \
  -o video.vtt
```

#### 生成带时间戳的 JSON

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@video.mp4" \
  -F "model=large-v2" \
  -F "language=zh" \
  -F "response_format=verbose_json" \
  -o video.json
```

#### 多说话人字幕（带说话人标记）

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@interview.mp4" \
  -F "model=large-v2" \
  -F "response_format=verbose_json" \
  -F "enable_diarization=true" \
  -F "min_speakers=2" \
  -F "max_speakers=3" \
  -o interview.json
```

### 方法三：Python 脚本

```python
import requests

def video_to_subtitle(video_path, output_format='srt', language=None):
    """
    将视频转换为字幕

    Args:
        video_path: 视频文件路径
        output_format: 输出格式 ('srt', 'vtt', 'verbose_json')
        language: 语言代码 ('zh', 'en' 等)，None 为自动检测
    """
    url = "http://localhost:8000/v1/audio/transcriptions"

    with open(video_path, 'rb') as f:
        files = {'file': f}
        data = {
            'model': 'large-v2',
            'response_format': output_format,
        }

        if language:
            data['language'] = language

        response = requests.post(url, files=files, data=data)

        if response.ok:
            return response.text
        else:
            raise Exception(f"转换失败: {response.text}")

# 使用示例
subtitle = video_to_subtitle('video.mp4', 'srt', 'zh')
with open('video.srt', 'w', encoding='utf-8') as f:
    f.write(subtitle)

print("字幕生成完成：video.srt")
```

## 📋 字幕格式说明

### SRT 格式

```srt
1
00:00:00,000 --> 00:00:05,200
这是第一句话

2
00:00:05,200 --> 00:00:10,500
这是第二句话
```

**特点：**
- 最常用的字幕格式
- 兼容几乎所有播放器
- 适合电影、视频

### VTT 格式

```vtt
WEBVTT

00:00:00.000 --> 00:00:05.200
这是第一句话

00:00:05.200 --> 00:00:10.500
这是第二句话
```

**特点：**
- Web 视频标准
- HTML5 原生支持
- 适合网页播放器

### Verbose JSON 格式

```json
{
  "text": "完整文本",
  "language": "zh",
  "duration": 120.5,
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
  ]
}
```

**特点：**
- 包含完整时间戳信息
- 词级精确对齐
- 可选说话人信息
- 适合后期编辑

## 🎯 使用场景

### 1. 视频字幕制作

```bash
# 为视频生成中文字幕
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@movie.mp4" \
  -F "model=large-v2" \
  -F "language=zh" \
  -F "response_format=srt" \
  -o movie.srt
```

### 2. 在线视频字幕

```bash
# 生成 VTT 用于 HTML5 video
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@lesson.mp4" \
  -F "model=large-v2" \
  -F "response_format=vtt" \
  -o lesson.vtt
```

在 HTML 中使用：
```html
<video controls>
  <source src="lesson.mp4" type="video/mp4">
  <track src="lesson.vtt" kind="subtitles" srclang="zh" label="中文">
</video>
```

### 3. 访谈/会议记录

```bash
# 多说话人识别
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@meeting.mp4" \
  -F "model=large-v2" \
  -F "response_format=verbose_json" \
  -F "enable_diarization=true" \
  -o meeting.json
```

### 4. 教学视频

```bash
# 精确时间戳，方便学习回顾
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@tutorial.mp4" \
  -F "model=large-v2" \
  -F "response_format=verbose_json" \
  -F "word_timestamps=true" \
  -o tutorial.json
```

## ⚙️ 高级配置

### 优化音频质量

如果视频音质较差：
```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@noisy_video.mp4" \
  -F "model=large-v2" \
  -F "temperature=0.0" \
  -F "response_format=srt" \
  -o output.srt
```

### 提供上下文提示

```bash
curl -X POST "http://localhost:8000/v1/audio/transcriptions" \
  -F "file=@tech_talk.mp4" \
  -F "model=large-v2" \
  -F "prompt=This is a technical presentation about AI and machine learning" \
  -F "response_format=srt" \
  -o tech_talk.srt
```

### 处理长视频

对于大于 25MB 的视频：
1. 先用 FFmpeg 压缩视频
2. 或提取音频单独处理

```bash
# 方法1：压缩视频
ffmpeg -i large_video.mp4 -b:v 1M -b:a 128k compressed.mp4

# 方法2：仅提取音频
ffmpeg -i large_video.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 audio.wav
```

## 🔧 技术细节

### 音频提取过程

1. 接收视频文件
2. 使用 FFmpeg 提取音频：
   - 转换为 WAV 格式
   - 采样率：16kHz
   - 声道：单声道
3. 送入 WhisperX 进行转录
4. 生成时间戳对齐
5. 可选：说话人分离
6. 格式化输出字幕

### 性能考虑

| 视频时长 | 处理时间（GPU） | 处理时间（CPU） |
|---------|----------------|----------------|
| 1 分钟 | ~5 秒 | ~30 秒 |
| 5 分钟 | ~20 秒 | ~2 分钟 |
| 30 分钟 | ~2 分钟 | ~15 分钟 |
| 1 小时 | ~4 分钟 | ~30 分钟 |

**注：** 实际时间取决于硬件配置和模型选择。

## 📊 质量优化建议

### 提高字幕质量

1. **选择合适的模型**：
   - 高质量：large-v2, large-v3
   - 平衡：medium
   - 快速：small, base

2. **指定语言**：
   ```bash
   -F "language=zh"  # 明确指定中文
   ```

3. **提供上下文**：
   ```bash
   -F "prompt=这是一个关于人工智能的技术讲座"
   ```

4. **调整温度参数**：
   ```bash
   -F "temperature=0.0"  # 更保守，减少幻觉
   ```

### 针对不同场景

| 场景 | 推荐配置 |
|------|---------|
| 电影/剧集 | model=large-v2, temperature=0.0 |
| 教学视频 | model=large-v2, word_timestamps=true |
| 访谈/会议 | model=large-v2, enable_diarization=true |
| 新闻/纪录片 | model=large-v2, language=zh |
| 快速预览 | model=small, response_format=text |

## 🐛 故障排除

### 问题：视频无法处理

**检查：**
```bash
ffmpeg -version
```

**解决：** 确保 FFmpeg 已正确安装

### 问题：字幕时间不准

**原因：** 可能是自动对齐失败

**解决：**
- 指定正确的语言
- 使用 verbose_json 格式查看详细信息
- 确保音频质量良好

### 问题：处理时间太长

**优化：**
1. 使用较小的模型（medium, small）
2. 提取音频单独处理
3. 使用 GPU 加速

### 问题：字幕乱码

**解决：**
```bash
# 保存时指定 UTF-8 编码
curl ... -o output.srt
iconv -f utf-8 -t utf-8 output.srt > output_fixed.srt
```

## 📚 相关资源

- [README.md](README.md) - 完整项目文档
- [API 文档](http://localhost:8000/docs) - 交互式 API 文档
- [FFmpeg 文档](https://ffmpeg.org/documentation.html) - 视频处理工具

## 💡 最佳实践

1. **预处理视频**：如果视频太大，先压缩或提取音频
2. **指定语言**：明确指定语言可提高准确度
3. **使用 GPU**：视频处理推荐使用 GPU 加速
4. **批量处理**：编写脚本批量处理多个视频
5. **后期校对**：自动生成的字幕建议人工校对

---

开始使用视频转字幕功能，让您的视频内容更易于访问和搜索！🎬✨
