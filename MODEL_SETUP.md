# 模型本地化配置说明

本服务已配置为从本地 `models` 目录加载模型，不会自动从网络下载。

## 修改内容

### 1. 代码修改

#### `backend/whisperx_service.py`
- 添加 `model_dir` 参数到 `__init__` 方法
- 修改 `load_model` 方法，检查本地模型是否存在
- 使用 `download_root` 参数指向本地目录
- 对齐模型也保存到 `models/align/` 子目录

#### `backend/api/v1/audio.py`
- 初始化 `WhisperXService` 时传入 `model_dir` 参数

### 2. 新增文件

#### `models/README.md`
- 详细的模型下载指南
- 三种下载方法说明
- 模型大小和性能对比
- 对齐模型和说话人分离模型说明
- 常见问题解答

#### `download_models.py`
- 交互式模型下载脚本
- 支持命令行参数
- 可下载单个或多个模型
- 可选下载对齐模型

#### `MODEL_SETUP.md`（本文件）
- 配置说明和使用指南

### 3. 文档更新

#### `README.md`
- 添加"下载模型"步骤
- 更新故障排除部分
- 添加模型相关问题解答

#### `CLAUDE.md`
- 添加模型下载命令
- 详细说明本地加载机制
- 扩展常见问题部分

## 使用方法

### 第一步：下载模型

**推荐方法 - 使用下载脚本：**

```bash
# 交互式选择并下载
python download_models.py

# 选项会提示：
# [1] large-v3
# [2] large-v2 (推荐)
# [3] medium
# [4] small
# [5] base
# [6] 下载所有模型
```

**或者指定模型名称：**

```bash
# 下载单个模型
python download_models.py --model large-v2

# 下载多个模型
python download_models.py --model large-v2 --model medium

# 下载所有模型
python download_models.py --all

# 下载对齐模型（可选）
python download_models.py --align zh en fr
```

### 第二步：验证模型

下载完成后，检查目录结构：

```bash
models/
├── large-v2/          # Whisper 模型
│   ├── config.json
│   ├── model.bin
│   └── ...
├── medium/            # 其他模型（如果下载了）
├── align/             # 对齐模型（首次使用时自动下载）
└── README.md
```

### 第三步：运行服务

```bash
# 确保已下载至少一个模型
python -m backend.main
```

服务启动时会读取 `models` 目录，使用时从这里加载模型。

## 工作原理

### 模型加载流程

1. **启动时**：服务初始化，设置 `model_dir="models"`
2. **首次请求**：
   - 检查模型是否存在：`models/large-v2/`
   - 如果不存在，返回 FileNotFoundError
   - 如果存在，加载模型到内存并缓存
3. **后续请求**：直接使用缓存的模型，无需重新加载

### 三种模型类型

1. **Whisper 主模型**（必需）
   - 位置：`models/large-v2/`、`models/medium/` 等
   - 用途：语音识别和转录
   - 下载方式：使用 `download_models.py`

2. **对齐模型**（可选，推荐）
   - 位置：`models/align/`
   - 用途：词级时间戳精确对齐
   - 下载方式：首次使用时自动下载，或使用 `download_models.py --align`

3. **说话人分离模型**（可选）
   - 位置：HuggingFace 缓存目录（`~/.cache/huggingface/`）
   - 用途：识别不同说话人
   - 下载方式：需要 HF_TOKEN，首次使用时自动下载

## 配置选项

### 修改模型目录

在 `.env` 文件中设置：

```env
MODEL_CACHE_DIR=/path/to/your/models
```

可以使用绝对路径或相对路径。

### 支持的模型

| 模型名 | 大小 | GPU内存 | 精度 | 速度 |
|--------|------|---------|------|------|
| large-v3 | ~3GB | ~10GB | 最高 | 慢 |
| large-v2 | ~3GB | ~10GB | 最高 | 慢 |
| medium | ~1.5GB | ~5GB | 高 | 中等 |
| small | ~500MB | ~2GB | 中等 | 快 |
| base | ~150MB | ~1GB | 低 | 最快 |

### 推荐配置

**生产环境：**
- 下载 `large-v2` 和 `medium`
- 使用 GPU 和 `float16` 计算类型
- 批次大小：16-32

**开发/测试环境：**
- 下载 `small` 或 `base`
- 可以使用 CPU
- 批次大小：4-8

**完整功能体验：**
- 下载 `large-v2`
- 设置 HF_TOKEN（用于说话人分离）
- 启用词级时间戳和说话人分离

## 常见问题

### Q: 模型一定要下载吗？
A: 是的，服务不会自动下载模型。必须先下载到 `models` 目录。

### Q: 可以使用已有的模型文件吗？
A: 可以，只需将模型文件夹复制到 `models` 目录即可。

### Q: 模型下载很慢怎么办？
A: 可以设置镜像：`export HF_ENDPOINT=https://hf-mirror.com`

### Q: 需要下载所有模型吗？
A: 不需要，至少下载一个即可。推荐 `large-v2` 或 `medium`。

### Q: 对齐模型必须下载吗？
A: 不必须，但推荐下载。它会在首次使用词级时间戳功能时自动下载。

### Q: 如何切换到不同的模型？
A: API 请求时指定 `model` 参数即可，例如 `model=medium`。

### Q: 模型占用多少磁盘空间？
A:
- 单个 large 模型：~3GB
- 单个 medium 模型：~1.5GB
- 对齐模型（每种语言）：~300MB
- 建议预留 10GB 空间

## 故障排除

### 启动时报错：Model not found

```
FileNotFoundError: Model 'large-v2' not found in models
```

**解决：**
```bash
python download_models.py --model large-v2
```

### API 调用报错：模型未找到

**检查：**
1. 模型文件夹是否存在：`models/large-v2/`
2. 文件夹内是否有文件：`config.json`、`model.bin` 等
3. `.env` 中的 `MODEL_CACHE_DIR` 设置是否正确

### 对齐失败

**原因：** 某些语言可能没有对齐模型

**解决：** 服务会自动降级到原始时间戳，无需特殊处理

## 优势

使用本地模型的优势：

1. **离线运行**：无需网络即可使用
2. **启动更快**：不用等待模型下载
3. **稳定可控**：模型版本固定，不受网络影响
4. **隐私安全**：模型本地存储，无网络传输
5. **企业友好**：适合内网环境部署

## 下一步

1. 下载所需模型
2. 验证模型文件
3. 启动服务测试
4. 查看 API 文档：http://localhost:8000/docs
5. 使用 Web 界面：http://localhost:8000

如有问题，请查看 `models/README.md` 或主 `README.md` 文档。
