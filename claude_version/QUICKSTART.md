# LangGIS 快速开始指南

## 5分钟快速上手

### 第一步：启动后端服务

打开 PowerShell 或 CMD，进入后端目录：

```powershell
cd backend
```

安装依赖（如果还没有）：
```powershell
pip install -r requirements.txt
```

初始化数据库和种子数据：
```powershell
python seed_buildings.py
```

启动后端服务：
```powershell
python main.py
```

您应该看到类似的输出：
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

### 第二步：启动前端服务

打开新的 PowerShell 或 CMD 窗口，进入前端目录：

```powershell
cd frontend
```

安装依赖（如果还没有）：
```powershell
npm install
```

启动开发服务器：
```powershell
npm run dev
```

您应该看到：
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5174/
```

### 第三步：打开浏览器并测试

1. 打开浏览器访问 `http://localhost:5174`
2. 等待地图加载完成（显示 CesiumJS 地图）
3. 点击地图上的灰色建筑方块
4. 对话框会弹出，显示建筑信息
5. 在输入框输入命令，例如：
   - `修改该建筑的高度为 150` - 修改高度
   - `改为住宅楼` - 修改用途
   - `查看建筑信息` - 查询信息

### 第四步：验证系统工作正常

可选：运行自动测试脚本来验证整个系统：

```powershell
cd backend
python test_system.py
```

预期输出：
```
✓ PASS: get_building_detail
✓ PASS: chat_height
✓ PASS: chat_usage
✓ PASS: chat_query
✓ PASS: chat_unknown
✓ PASS: invalid_building

总计: 6/6 测试通过
🎉 所有测试通过！系统正常运行。
```

## 故障排除

### 问题 1：后端无法启动

**错误信息**：`ModuleNotFoundError: No module named 'app'`

**解决方案**：
```powershell
# 确保在 backend/app 目录中有 __init__.py
# 如果没有，创建一个空的 __init__.py 文件
touch __init__.py
```

### 问题 2：前端地图不显示

**原因**：可能是浏览器不支持 WebGL 或网络问题

**解决方案**：
1. 打开浏览器开发工具（F12）
2. 查看 Console 标签，查看是否有错误信息
3. 确保后端服务正在运行
4. 刷新页面

### 问题 3：建筑对话框打不开

**原因**：可能是建筑加载失败

**解决方案**：
1. 打开浏览器控制台，查看 Network 标签
2. 检查 `/buildings.json` 是否成功加载
3. 确保数据库中有建筑数据
4. 运行 `python seed_buildings.py` 重新生成种子数据

### 问题 4：修改建筑属性时后端返回错误

**原因**：可能是数据格式不正确

**解决方案**：
1. 检查浏览器控制台的网络请求
2. 确保建筑 ID 存在于数据库
3. 查看后端日志输出，查看具体错误信息

### 问题 5：CORS 错误 - 前端无法调用后端 API

**错误信息**：`Access to fetch... has been blocked by CORS policy`

**原因**：后端 CORS 配置中的端口与前端实际运行端口不匹配

**解决方案**：
1. 确保后端 CORS 配置包含前端所用端口（通常是 5174）
2. 后端配置文件：`backend/app/core/config.py`
3. 检查 `CORS_ORIGINS` 包含：
   ```python
   CORS_ORIGINS: List[str] = [
       "http://localhost:5173",
       "http://localhost:5174",  # ← 确保包含这行
       "http://127.0.0.1:5173",
       "http://127.0.0.1:5174",
       "http://localhost:3000"
   ]
   ```
4. 修改后重启后端服务
5. 清除浏览器缓存，刷新页面

## 常见命令

| 目的 | 命令 |
|------|------|
| 启动后端 | `cd backend/app && python main.py` |
| 启动前端 | `cd frontend && npm run dev` |
| 生成种子数据 | `cd backend && python seed_buildings.py` |
| 导出建筑为 JSON | `cd backend && python export_buildings.py` |
| 运行系统测试 | `cd backend && python test_system.py` |
| 构建生产版本 | `cd frontend && npm run build` |

## 启用 OpenAI LLM（可选）

如果想使用更智能的意图识别：

1. 获取 OpenAI API Key：https://platform.openai.com/api-keys

2. 在 backend 目录创建 `.env` 文件：
```
OPENAI_API_KEY=sk-your_api_key_here
```

3. 重启后端服务

系统会自动检测 API Key 并使用 LLM 模式。

## 修改建筑数据

### 查看数据库中的建筑

```python
# 在 backend 目录创建 check_buildings.py
from app.core.database import SessionLocal
from app.models.building import Building

db = SessionLocal()
buildings = db.query(Building).all()
for b in buildings:
    print(f"ID: {b.id}, Name: {b.name}, Height: {b.height}m")
```

运行：
```powershell
python check_buildings.py
```

### 添加新建筑

在 `seed_buildings.py` 中修改建筑数据：

```python
buildings = [
    {
        "name": "My Custom Building",
        "height": 120,
        "usage": "办公楼",
        "area": 10000,
        "location": {"lon": 116.4074, "lat": 39.9042},
    },
    # ... 其他建筑
]
```

然后重新运行 `python seed_buildings.py`

## 下一步

- 📖 [完整文档](./IMPLEMENTATION_GUIDE.md)
- 🎨 [自定义地图样式](./frontend/src/composables/useMap.ts)
- 🔧 [添加新的意图类型](./backend/app/services/llm_service.py)
- 📊 [系统架构图](./architecture.md)

## 需要帮助？

1. 查看浏览器控制台和后端日志
2. 检查 [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md) 中的故障排除部分
3. 运行 `test_system.py` 验证系统状态

祝您使用愉快！ 🚀
