# 🔍 CORS 错误诊断和修复

## 问题症状
```
Access to fetch at 'http://localhost:8000/api/v1/buildings/chat' 
from origin 'http://localhost:5174' has been blocked by CORS policy
```

## 根本原因分析

### 可能的原因（按优先级）

1. ❌ **后端未正确启动或 CORS 中间件未激活**
   - 症状：配置正确，但仍然被阻止
   - 解决：完全重启后端，确保看到 `Uvicorn running` 消息

2. ❌ **浏览器缓存导致旧代码运行**
   - 症状：修改了代码但错误仍然存在
   - 解决：硬性刷新浏览器（Ctrl+Shift+R）

3. ❌ **端口 8000 被其他进程占用**
   - 症状：后端启动失败或无响应
   - 解决：检查并杀死占用端口的进程

4. ❌ **前端和后端版本不同步**
   - 症状：某些请求工作，某些不工作
   - 解决：确保两个都是最新代码

## ✅ 逐步修复指南

### Step 1: 完全关闭所有服务

```powershell
# 在所有终端中按 Ctrl+C 停止服务

# 等待 5 秒确保进程完全关闭
Start-Sleep -Seconds 5
```

### Step 2: 检查端口占用（Windows）

```powershell
# 检查 8000 和 5174 端口
netstat -ano | Select-String ":8000"
netstat -ano | Select-String ":5174"

# 如果有输出，说明进程仍在运行
# PID 在最后一列，可以用以下命令杀死：
taskkill /PID <PID> /F
```

### Step 3: 清除 Python 缓存

```powershell
# 删除 __pycache__ 和 .pyc 文件
cd backend
Get-ChildItem -Recurse -Include "__pycache__" | Remove-Item -Recurse -Force
Get-ChildItem -Recurse -Include "*.pyc" | Remove-Item -Force
```

### Step 4: 重新启动后端

```powershell
cd backend/app

# 使用诊断脚本启动
python run_server.py

# 或者直接启动
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**关键：确保看到这个输出：**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 5: 启动前端

```powershell
cd frontend
npm run dev
```

**关键：确保看到这个输出：**
```
➜  Local:   http://localhost:5174/
```

### Step 6: 硬性刷新浏览器

```
1. 打开浏览器访问 http://localhost:5174
2. 按 Ctrl+Shift+R（Windows/Linux）或 Cmd+Shift+R（Mac）
3. 或右键刷新按钮 → "清空缓存并硬性重新加载"
```

### Step 7: 测试

```
1. 打开浏览器开发者工具（F12）
2. 点击地图上的建筑
3. 输入消息，按 Enter
4. 检查 Network 标签：
   - POST /api/v1/buildings/chat
   - 状态码应该是 200，不是 CORS 错误
```

## 🧪 快速测试 API

### 使用 curl 测试（绕过浏览器 CORS）

```bash
# 获取建筑列表
curl http://localhost:8000/api/v1/buildings/

# 发送对话消息
curl -X POST http://localhost:8000/api/v1/buildings/chat \
  -H "Content-Type: application/json" \
  -d '{"building_id": 1, "message": "修改高度为 100"}'

# 如果这些命令成功（返回 JSON），说明后端正常
```

### 使用浏览器测试

```javascript
// 在浏览器控制台执行
fetch('http://localhost:8000/api/v1/buildings/')
  .then(r => r.json())
  .then(data => console.log('✅ API 正常:', data))
  .catch(err => console.log('❌ API 错误:', err))
```

## 🔍 高级诊断

### 检查后端日志

后端启动时应该输出：
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

如果没看到这些，说明启动失败。检查：
- 是否有错误消息？
- 数据库是否连接？
- 依赖是否完整？

### 检查浏览器网络标签

1. F12 打开开发者工具
2. 点击"Network"标签
3. 发送消息
4. 找到 POST 请求：`api/v1/buildings/chat`
5. 检查：
   - **Headers**: Response Headers 中应该有 `Access-Control-Allow-Origin: http://localhost:5174`
   - **Preview**: 应该显示 JSON 响应
   - **Status**: 应该是 200，不是 CORS 错误

## ❓ 如果仍然不工作

### 检查清单

- [ ] 后端已启动（看到 `Uvicorn running`）
- [ ] 前端已启动（看到 `Local: http://localhost:5174`）
- [ ] 配置文件 `config.py` 包含 `localhost:5174`
- [ ] 浏览器已硬性刷新（Ctrl+Shift+R）
- [ ] 没有防火墙阻止 localhost 通信
- [ ] MySQL 数据库正在运行

### 核心检查

```python
# 在后端 Python 交互式终端检查配置
from app.core.config import settings
print(settings.CORS_ORIGINS)
# 应该包含：'http://localhost:5174'
```

### 如果还是不行

1. 重新安装依赖：
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

2. 重新初始化数据库：
   ```bash
   python seed_buildings.py
   ```

3. 查看完整的后端日志（添加调试）：
   ```bash
   python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000 --log-level debug
   ```

## 📌 关键要点

✅ **必须做**
- 重启后端（关键！）
- 硬性刷新浏览器
- 确保两个服务都运行

❌ **常见错误**
- 只修改配置不重启后端
- 只清除浏览器缓存不清除代码缓存
- 同时启动多个后端实例
- 防火墙阻止 localhost 通信

## 📚 相关文件

- `backend/app/core/config.py` - CORS 配置
- `backend/app/main.py` - 中间件配置
- `backend/app/run_server.py` - 启动诊断脚本
- `backend/app/start.ps1` - PowerShell 启动脚本

---

**最后尝试：完全重启整个系统**

1. 关闭所有终端和浏览器
2. 等待 10 秒
3. 重新启动后端
4. 重新启动前端
5. 打开浏览器
6. 硬性刷新 (Ctrl+Shift+R)
7. 测试

---

如果这样还不行，请收集以下信息并寻求帮助：
- 后端启动日志（完整输出）
- 浏览器网络标签截图
- `config.py` 中 CORS_ORIGINS 的值
