# 启动脚本使用指南

本项目提供了多个启动脚本，方便快速启动 WhisperX API 服务。

## 📝 脚本说明

### Windows 脚本

| 脚本 | 用途 | 特点 |
|------|------|------|
| `start.bat` | 生产模式启动 | 稳定运行，监听 0.0.0.0:8000 |
| `start_dev.bat` | 开发模式启动 | 自动重载，代码修改后自动重启 |

### Linux/Mac 脚本

| 脚本 | 用途 | 特点 |
|------|------|------|
| `start.sh` | 生产模式启动 | 稳定运行，监听 0.0.0.0:8000 |
| `start_dev.sh` | 开发模式启动 | 自动重载，代码修改后自动重启 |

## 🚀 快速开始

### Windows

**生产模式：**
```cmd
start.bat
```

**开发模式：**
```cmd
start_dev.bat
```

### Linux/Mac

**生产模式：**
```bash
./start.sh
```

**开发模式：**
```bash
./start_dev.sh
```

## 📋 启动前检查

脚本会自动检查以下内容：

1. ✅ **虚拟环境**：是否存在 `venv/` 目录
2. ⚠️ **模型文件**：是否下载了至少一个模型
3. ⚠️ **环境配置**：是否存在 `.env` 文件

如果检测到问题，脚本会给出提示和建议。

## 🌐 访问地址

启动成功后，可以通过以下地址访问：

| 服务 | 地址 | 说明 |
|------|------|------|
| Web 界面 | http://localhost:8000 | 用户友好的转录界面 |
| API 文档 | http://localhost:8000/docs | Swagger UI 交互式文档 |
| 健康检查 | http://localhost:8000/health | 服务状态检查 |
| API 端点 | http://localhost:8000/v1/audio/transcriptions | OpenAI 兼容接口 |

### 局域网访问

由于服务监听 `0.0.0.0`，局域网内的其他设备也可以访问：

```
http://[你的IP地址]:8000
```

查看本机 IP：
- **Windows**: `ipconfig`
- **Linux/Mac**: `ifconfig` 或 `ip addr`

## ⚙️ 脚本功能

### 自动检查

1. **虚拟环境检查**
   ```
   [错误] 未找到虚拟环境！
   请先运行: python -m venv venv
   ```

2. **模型文件检查**
   ```
   [警告] 未检测到模型文件！
   请先运行: python download_models.py
   ```

3. **配置文件检查**
   ```
   [警告] 未找到 .env 文件，使用默认配置
   建议复制 .env.example 为 .env 并修改配置
   ```

### 启动流程

```
[1/3] 激活虚拟环境...
[2/3] 检查环境配置...
[3/3] 启动服务...
```

### 服务信息显示

```
----------------------------------------
服务信息:
  - 监听地址: 0.0.0.0:8000
  - Web界面: http://localhost:8000
  - API文档: http://localhost:8000/docs
  - 健康检查: http://localhost:8000/health
----------------------------------------
```

## 🔧 开发模式特性

使用 `start_dev` 脚本启动开发模式，具有以下特性：

1. **自动重载**：修改 Python 代码后自动重启服务
2. **实时调试**：方便开发和测试
3. **详细日志**：显示更多调试信息

适用场景：
- 🔨 开发新功能
- 🐛 调试问题
- 🧪 测试修改

## 🛑 停止服务

### 正常停止

按 `Ctrl + C` 优雅停止服务。

### 强制停止

如果服务无响应：

**Windows:**
```cmd
# 查找进程
tasklist | findstr python

# 强制结束
taskkill /F /PID [进程ID]
```

**Linux/Mac:**
```bash
# 查找进程
ps aux | grep uvicorn

# 强制结束
kill -9 [进程ID]

# 或一键结束
pkill -f uvicorn
```

## 📊 配置端口

如需修改端口，编辑脚本中的启动命令：

**修改前：**
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

**修改后（例如使用 9000 端口）：**
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 9000
```

或者在 `.env` 文件中设置：
```env
PORT=9000
```

## 🔍 常见问题

### Q: 脚本无法执行
**Windows:**
- 确保文件是 `.bat` 后缀
- 双击运行或在 cmd 中执行

**Linux/Mac:**
- 添加执行权限：`chmod +x start.sh`
- 或使用 `bash start.sh` 运行

### Q: 提示"未找到虚拟环境"
创建虚拟环境：
```bash
python -m venv venv
```

### Q: 提示"未找到模型"
下载模型：
```bash
python download_models.py --model large-v2
```

### Q: 端口被占用
修改端口或停止占用端口的程序：

**Windows:**
```cmd
netstat -ano | findstr :8000
taskkill /F /PID [进程ID]
```

**Linux/Mac:**
```bash
lsof -ti:8000 | xargs kill -9
```

### Q: 如何后台运行？

**Linux/Mac:**
```bash
# 使用 nohup
nohup ./start.sh > output.log 2>&1 &

# 或使用 screen
screen -S whisperx
./start.sh
# 按 Ctrl+A 然后按 D 分离

# 恢复 screen
screen -r whisperx
```

**Windows:**
使用 Windows 服务或任务计划程序。

## 📦 生产部署

生产环境建议：

1. **使用进程管理器**：
   - Linux: systemd, supervisor
   - Windows: NSSM (Non-Sucking Service Manager)

2. **反向代理**：
   - Nginx
   - Apache
   - Caddy

3. **配置示例**（Nginx）：
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # 增加超时时间（音频处理可能需要较长时间）
        proxy_read_timeout 300s;
        proxy_connect_timeout 300s;
    }
}
```

## 🎯 最佳实践

1. **开发阶段**：使用 `start_dev` 脚本，享受自动重载
2. **测试阶段**：使用 `start` 脚本，模拟生产环境
3. **生产环境**：使用进程管理器 + 反向代理
4. **定期检查**：访问 `/health` 端点监控服务状态
5. **日志管理**：重定向输出到日志文件

## 📚 相关文档

- [README.md](README.md) - 完整项目文档
- [MODEL_SETUP.md](MODEL_SETUP.md) - 模型配置指南
- [CLAUDE.md](CLAUDE.md) - 开发者指南

## 💡 提示

- 首次启动可能需要较长时间加载模型（10-30秒）
- 确保有足够的系统资源（GPU/CPU 和内存）
- 建议使用 GPU 以获得更好的性能
- 开发模式会消耗更多资源，生产环境使用标准模式

---

享受使用 WhisperX API 服务！🎉
