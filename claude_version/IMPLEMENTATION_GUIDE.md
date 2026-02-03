# LangGIS - 智能地理信息系统

## 功能说明

LangGIS 是一个智能地理信息系统，支持在 3D 地图上显示建筑物，并通过自然语言与建筑物进行交互。

### 核心功能

1. **3D 地图展示**：使用 CesiumJS 显示建筑物的三维视图
2. **建筑点击交互**：点击地图上的建筑物，打开对话框
3. **自然语言处理**：通过自然语言命令修改建筑物属性
4. **意图识别**：支持基于规则和 LLM 两种意图识别方式
   - 规则引擎：无需依赖外部 API，速度快
   - LLM 引擎：使用 OpenAI API，识别准确度高

### 支持的命令

| 命令示例 | 操作 | 备注 |
|---------|------|------|
| 修改该建筑的高度为 80 | 更新建筑高度 | 支持任何数值 |
| 改为住宅楼 | 更新建筑用途 | 支持: 办公楼、住宅楼、商业建筑等 |
| 查看建筑信息 | 查询建筑详情 | 返回完整的建筑数据 |

## 系统架构

```
frontend/                 # Vue 3 + TypeScript 前端
├── src/
│   ├── App.vue          # 主应用组件
│   ├── components/
│   │   └── BuildingChatDialog.vue  # 对话框组件
│   ├── composables/
│   │   ├── useMap.ts    # 地图管理 composable
│   │   └── useChat.ts   # 对话管理 composable
│   └── views/

backend/                 # FastAPI 后端
├── app/
│   ├── main.py         # 应用入口
│   ├── core/
│   │   ├── config.py   # 配置文件
│   │   └── database.py # 数据库配置
│   ├── models/
│   │   └── building.py # 建筑数据模型
│   ├── schemas/
│   │   └── building.py # Pydantic 模式
│   ├── routers/
│   │   └── buildings.py # 建筑路由 API
│   └── services/
│       └── llm_service.py # LLM 意图识别服务
├── requirements.txt    # Python 依赖
└── seed_buildings.py   # 数据初始化脚本
```

## 安装与运行

### 前置条件

- Node.js 16+
- Python 3.8+
- MySQL 5.7+

### 后端配置

1. 安装依赖：
```bash
cd backend
pip install -r requirements.txt
```

2. 创建环境文件（可选，用于 LLM）：
```bash
cp .env.example .env
# 编辑 .env，添加 OPENAI_API_KEY（可选）
```

3. 初始化数据库和种子数据：
```bash
python seed_buildings.py
```

4. 启动后端服务：
```bash
cd app
python main.py
# 或使用 uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 前端配置

1. 安装依赖：
```bash
cd frontend
npm install
```

2. 启动开发服务器：
```bash
npm run dev
```

3. 打开浏览器访问 `http://localhost:5174`

## 使用示例

### 1. 修改建筑高度
```
用户：修改该建筑的高度为 120
系统：已将建筑的高度改为 120m
```

### 2. 修改建筑用途
```
用户：改为住宅楼
系统：已将建筑的用途改为住宅楼
```

### 3. 查询建筑信息
```
用户：查看建筑信息
系统：建筑信息 - 名称: Building1, 高度: 100m, 用途: 办公楼, 面积: 5000m²
```

## 配置 OpenAI API（可选）

如果需要更智能的意图识别，可以配置 OpenAI API：

1. 获取 API Key：访问 https://platform.openai.com/api-keys

2. 创建 `.env` 文件：
```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxx
```

3. 重启后端服务

系统会自动检测 API Key，如果存在则使用 LLM 模式，否则使用规则引擎。

## API 文档

### POST /api/v1/buildings/chat

**请求**：
```json
{
  "building_id": 1,
  "message": "修改该建筑的高度为 80"
}
```

**响应**：
```json
{
  "response": "已将建筑的高度改为 80m",
  "action": "update_height",
  "details": {
    "new_height": 80
  },
  "method": "rule_based"  // 或 "llm_based"
}
```

## 故障排除

### 地图不显示
- 确保浏览器支持 WebGL
- 检查网络连接
- 查看浏览器控制台的错误信息

### 后端返回 404 错误
- 确保建筑 ID 存在于数据库
- 检查 API 路由是否正确：`http://localhost:8000/api/v1/buildings/chat`

### LLM 功能不工作
- 检查 `.env` 文件中的 OPENAI_API_KEY 是否正确
- 检查 OpenAI API 配额是否充足
- 查看后端日志中的错误信息

## 开发指南

### 添加新的意图类型

在 `backend/app/services/llm_service.py` 中修改 `_rule_based_intent` 方法：

```python
def _rule_based_intent(self, message: str, building_info: dict) -> dict:
    # 添加新的关键词匹配
    if '新关键词' in message:
        return {
            "action": "new_action",
            "parameters": {"key": "value"},
            "confidence": 0.9,
            "method": "rule_based"
        }
```

然后在 `backend/app/routers/buildings.py` 中添加处理逻辑：

```python
elif action == "new_action":
    # 执行新操作
    pass
```

### 扩展支持的建筑属性

1. 在数据库模型 `backend/app/models/building.py` 中添加新字段
2. 在 Pydantic schema `backend/app/schemas/building.py` 中更新模式
3. 在 `llm_service.py` 中添加相应的意图识别逻辑

## 性能优化建议

1. **缓存建筑数据**：在前端缓存建筑列表，减少 API 调用
2. **分页加载**：对大量建筑数据使用分页加载
3. **CDN 加速**：使用 CDN 加速地图瓷砖和资源加载
4. **数据库索引**：在 `location` 字段上创建空间索引

## 许可证

MIT

## 贡献指南

欢迎提交 Pull Request 和 Issue！

## 联系方式

有问题或建议？请提交 Issue 或联系开发团队。
