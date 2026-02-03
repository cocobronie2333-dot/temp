# LangGIS 系统架构

## 高层架构

```
┌─────────────────────────────────────────────────────────────┐
│                      用户界面 (Web Browser)                   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Vue 3 + TypeScript 前端应用                    │  │
│  │                                                        │  │
│  │  ┌─────────────────────────────────────────────┐     │  │
│  │  │          App.vue (主容器)                   │     │  │
│  │  │                                             │     │  │
│  │  │ ┌────────────────────┐  ┌──────────────┐  │     │  │
│  │  │ │   CesiumJS 地图    │  │ 建筑对话框   │  │     │  │
│  │  │ │  (useMap.ts)       │  │BuildingChat  │  │     │  │
│  │  │ │                    │  │Dialog.vue    │  │     │  │
│  │  │ │ • 加载建筑数据     │  │              │  │     │  │
│  │  │ │ • 渲染3D盒体       │  │ • 显示消息   │  │     │  │
│  │  │ │ • 处理点击事件     │  │ • 用户输入   │  │     │  │
│  │  │ │ • 中心化地图       │  │ • LLM响应    │  │     │  │
│  │  │ └────────────────────┘  └──────────────┘  │     │  │
│  │  │                                             │     │  │
│  │  │  HTTP POST /api/v1/buildings/chat          │     │  │
│  │  │  {building_id, message}                    │     │  │
│  │  └─────────────────────────────────────────────┘     │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               │ HTTP
                               │
        ┌──────────────────────▼───────────────────────┐
        │    FastAPI 后端 (localhost:8000)              │
        │                                               │
        │  ┌───────────────────────────────────────┐  │
        │  │    Building Routers                   │  │
        │  │  (/api/v1/buildings/*)                │  │
        │  │                                       │  │
        │  │  • GET /buildings           获取列表   │  │
        │  │  • GET /buildings/{id}      获取详情   │  │
        │  │  • POST /buildings/chat     对话接口   │  │
        │  │    ↓                                   │  │
        │  │  Intent Recognition Service            │  │
        │  │  (llm_service.py)                      │  │
        │  │                                       │  │
        │  │  ┌─────────────────────────────────┐ │  │
        │  │  │  Rule-based Intent Parser       │ │  │
        │  │  │  (使用正则表达式)                 │ │  │
        │  │  │                                 │ │  │
        │  │  │  • 修改高度: /高度.*?(\d+)/     │ │  │
        │  │  │  • 修改用途: /办公|住宅|商业/   │ │  │
        │  │  │  • 查询信息: /查看|查询|信息/   │ │  │
        │  │  └─────────────────────────────────┘ │  │
        │  │           或                          │  │
        │  │  ┌─────────────────────────────────┐ │  │
        │  │  │  LLM-based Intent Parser        │ │  │
        │  │  │  (使用 OpenAI API)               │ │  │
        │  │  │                                 │ │  │
        │  │  │  • 更准确的自然语言理解         │ │  │
        │  │  │  • 支持复杂命令                 │ │  │
        │  │  │  • 需要 OPENAI_API_KEY         │ │  │
        │  │  └─────────────────────────────────┘ │  │
        │  │    ↓                                   │  │
        │  │  Execute Action & Update Database     │  │
        │  │                                       │  │
        │  │  • update_height: building.height    │  │
        │  │  • update_usage: building.usage      │  │
        │  │  • query_info: 返回建筑信息         │  │
        │  └───────────────────────────────────────┘  │
        │           ↓ SQLAlchemy ORM              │
        └───────────┼────────────────────────────────┘
                    │
        ┌───────────▼──────────────────────┐
        │    MySQL 数据库                   │
        │  (langgis_db)                     │
        │                                   │
        │  ┌─────────────────────────────┐ │
        │  │  buildings 表                 │ │
        │  │                              │ │
        │  │  • id (PRIMARY KEY)          │ │
        │  │  • name (VARCHAR)            │ │
        │  │  • height (FLOAT)            │ │
        │  │  • usage (VARCHAR)           │ │
        │  │  • area (FLOAT)              │ │
        │  │  • location (JSON)           │ │
        │  │    {lon, lat}                │ │
        │  │  • properties (JSON)         │ │
        │  └─────────────────────────────┘ │
        └─────────────────────────────────┘
```

## 数据流

### 1. 初始化流程

```
用户打开应用
    ↓
Vue 3 组件挂载 (App.vue)
    ↓
useMap composable 初始化
    ↓
加载 public/buildings.json
    ↓
CesiumJS Viewer 初始化
    ↓
遍历建筑数据，创建 Cesium Entity (3D 盒体)
    ↓
地图自动中心化到建筑数据
    ↓
显示完成
```

### 2. 用户交互流程

```
用户点击地图上的建筑
    ↓
LEFT_CLICK 事件触发 (useMap.ts)
    ↓
检测点击是否在建筑上
    ↓
更新 selectedBuilding ref
    ↓
BuildingChatDialog 组件显示
    ↓
显示建筑信息和建议命令
```

### 3. 对话处理流程

```
用户在对话框中输入消息
    ↓
按 Enter 或点击"发送"按钮
    ↓
handleSendMessage 方法执行
    ↓
POST 到 /api/v1/buildings/chat
{
    "building_id": 1,
    "message": "修改该建筑的高度为 150"
}
    ↓
后端接收请求
    ↓
LLM 服务识别意图
    ├─ Rule-based: 使用正则表达式匹配
    └─ LLM-based: 调用 OpenAI API
    ↓
根据意图执行对应操作
    ├─ update_height: 更新数据库 height 字段
    ├─ update_usage: 更新数据库 usage 字段
    └─ query_info: 返回建筑详细信息
    ↓
返回 ChatResponse
{
    "response": "已将建筑的高度改为 150m",
    "action": "update_height",
    "details": {"new_height": 150},
    "method": "rule_based"
}
    ↓
前端接收响应
    ↓
更新对话框中的消息
    ↓
可选：更新 selectedBuilding 对象的属性
    ↓
显示完成
```

## 组件关系图

```
App.vue
├── useMap composable
│   ├── initializeMap()
│   ├── selectedBuilding (ref)
│   ├── isMapReady (ref)
│   └── displayBuildings()
│       └── handleBuildingClick callback
│
├── BuildingChatDialog.vue
│   ├── Props: building, isOpen
│   ├── Emits: close, sendMessage, updateBuilding
│   ├── Messages (ref)
│   ├── inputMessage (ref)
│   ├── isLoading (ref)
│   ├── error (ref)
│   └── Methods:
│       ├── handleSendMessage()
│       ├── addAssistantMessage()
│       └── addErrorMessage()
│
└── handleSendMessage()
    ├── POST /api/v1/buildings/chat
    ├── 处理响应
    └── 更新 UI
```

## 意图识别系统

### Rule-Based Intent Parser (默认)

**优点**：
- 不需要外部 API
- 速度快 (毫秒级)
- 完全离线运行

**缺点**：
- 只支持预定义的命令
- 需要精确匹配关键词

**支持的模式**：

| 操作 | 正则表达式 | 示例 |
|------|-----------|------|
| 修改高度 | `(?:修改\|改\|设置).*?(?:高度\|height).*?(\d+)` | "修改高度为 150" |
| 修改用途 | `(?:修改\|改\|设置).*?(办公\|住宅\|商业...)` | "改为住宅楼" |
| 查询信息 | `(?:查看\|查询\|显示\|获取\|信息)` | "查看建筑信息" |

### LLM-Based Intent Parser (可选)

**优点**：
- 支持复杂的自然语言
- 更高的准确率
- 可扩展性强

**缺点**：
- 需要 OpenAI API Key
- 有 API 调用成本
- 稍慢 (秒级)

**工作原理**：
1. 将用户消息和建筑信息发送给 OpenAI
2. 通过 GPT 进行意图识别和参数提取
3. 返回结构化的意图结果

## 数据模型

### Building ORM 模型

```python
class Building(Base):
    __tablename__ = "buildings"
    
    id: int (PRIMARY KEY)
    name: str
    height: float (单位: 米)
    usage: str (用途分类)
    area: float (单位: 平方米)
    location: dict ({"lon": float, "lat": float})
    properties: dict (扩展属性)
```

### API 请求/响应模型

**ChatMessage (请求)**：
```python
{
    "building_id": int,
    "message": str
}
```

**ChatResponse (响应)**：
```python
{
    "response": str,
    "action": str | None,  # "update_height", "update_usage", "query_info", None
    "details": dict | None,  # 操作细节
    "method": str  # "rule_based", "llm_based"
}
```

## 地图渲染详情

### 3D 建筑盒体参数

```javascript
{
    position: Cesium.Cartesian3.fromDegrees(lon, lat, height / 2),
    box: {
        dimensions: new Cesium.Cartesian3(50, 50, height),  // 50m x 50m x 高度(m)
        material: Cesium.Color.fromCssColorString('#BFBFBF').withAlpha(0.7),
    },
    id: building.id,  // 用于点击识别
    name: building.name
}
```

### 点击检测

```javascript
// 使用 ScreenSpaceEventHandler 检测点击
handler.setInputAction(function onLeftClick(movement) {
    const pickedObject = viewer.scene.pick(movement.position);
    
    if (Cesium.defined(pickedObject)) {
        const building = pickedObject.id;
        if (building && building.id) {
            // 建筑被点击
            selectedBuilding.value = building;
        }
    }
}, Cesium.ScreenSpaceEventType.LEFT_CLICK);
```

## 性能优化

### 前端优化

- **数据分页**：分批加载建筑数据 (尚未实现)
- **瓷砖缓存**：CesiumJS 自动缓存地图瓷砖
- **对象池**：复用 3D Entity 对象 (尚未实现)
- **Lazy Loading**：需要时加载建筑数据 (尚未实现)

### 后端优化

- **数据库索引**：在 location 字段上创建空间索引 (尚未实现)
- **查询缓存**：使用 Redis 缓存热点数据 (尚未实现)
- **连接池**：SQLAlchemy 连接池管理
- **异步处理**：支持异步 API 调用 (尚未实现)

## 依赖关系

### 前端依赖

```
Vue 3 (^3.3.0)
├── CesiumJS (^1.125.0)  # 3D 地图引擎
├── TypeScript
├── Vite (^5.0.0)        # 构建工具
└── OpenStreetMap        # 地图数据源
```

### 后端依赖

```
FastAPI (0.115.0)
├── SQLAlchemy (2.0.35)  # ORM
├── PyMySQL (1.1.1)      # MySQL 驱动
├── Pydantic (2.9.2)     # 数据验证
├── OpenAI (≥1.0.0)      # LLM (可选)
└── Python 3.8+
```

### 数据库

```
MySQL 5.7+
└── langgis_db
    └── buildings 表
        ├── id (INT, PK)
        ├── name (VARCHAR)
        ├── height (FLOAT)
        ├── usage (VARCHAR)
        ├── area (FLOAT)
        ├── location (JSON)
        └── properties (JSON)
```

## 扩展点

### 1. 添加新的意图类型

在 `llm_service.py` 中修改 `_rule_based_intent()` 方法，添加新的关键词匹配规则。

### 2. 添加新的建筑属性

1. 在 `Building` 模型中添加新字段
2. 在 Pydantic schema 中更新模式
3. 在意图识别中添加相应逻辑

### 3. 集成第三方 LLM

替换 OpenAI 调用，使用其他 LLM API（如 Claude、Gemini 等）。

### 4. 实时更新

使用 WebSocket 实现地图的实时更新，多用户实时协作。

## 部署架构

```
┌──────────────────┐
│   Nginx/Apache   │ (反向代理)
└──────┬───────────┘
       │
       ├─────────────┬──────────────┐
       │             │              │
    ┌──▼──┐      ┌──▼──┐      ┌──▼──┐
    │前端1│      │后端1│      │后端2│ (负载均衡)
    └─────┘      └──┬──┘      └──┬──┘
                    │            │
                    └────┬───────┘
                         │
                    ┌────▼─────┐
                    │  MySQL   │
                    │(主从复制)│
                    └──────────┘
```

## 部署前检查清单

- [ ] 数据库已创建且包含种子数据
- [ ] 后端环境变量已配置（如需要 LLM）
- [ ] 前端构建成功 (npm run build)
- [ ] CORS 配置正确
- [ ] SSL/TLS 证书已配置（生产环境）
- [ ] 日志系统已配置
- [ ] 备份策略已制定

## 监控和日志

### 后端日志

- 位置：后端应用输出和 FastAPI 日志
- 包含：请求日志、意图识别详情、数据库操作

### 前端日志

- 位置：浏览器开发工具 Console
- 包含：加载状态、API 调用、错误信息

### 推荐配置

```python
# logging 配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

更新于：2024 年
版本：1.0.0
