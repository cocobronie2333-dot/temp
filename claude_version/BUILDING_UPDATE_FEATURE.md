# 建筑颜色和高度实时更新功能

## 功能说明

现在系统支持通过聊天与建筑交互，修改其颜色和高度，地图会实时同步显示变化。

## 后端改动

### 1. 建筑模型 (`backend/app/models/building.py`)
- 添加 `color` 字段：存储十六进制颜色代码，默认为 `#FF0000`（红色）

### 2. 数据 Schema (`backend/app/schemas/building.py`)
- 添加 `color` 字段到 `BuildingBase`
- 修改 `geometry` 为 `location` 字段（JSON 格式坐标）

### 3. 聊天 API (`backend/app/routers/buildings.py`)
- 更新 `ChatResponse` 模型，添加 `building` 字段返回完整的更新后建筑信息
- 添加 `update_color` 操作支持
- 所有修改操作都返回完整的建筑信息（便于前端同步更新）

### 4. LLM 服务 (`backend/app/services/llm_service.py`)
- 规则引擎增加颜色识别能力
- 支持的颜色关键词：
  - 红/红色/red → #FF0000
  - 蓝/蓝色/blue → #0000FF
  - 绿/绿色/green → #00FF00
  - 黄/黄色/yellow → #FFFF00
  - 橙/橙色/orange → #FFA500
  - 紫/紫色/purple → #800080
  - 灰/灰色/gray → #808080
  - 黑/黑色/black → #000000
  - 白/白色/white → #FFFFFF

## 前端改动

### 1. 地图组件 (`frontend/src/composables/useMap.ts`)
- 添加 `color` 字段到 `Building` 接口
- 实现 `updateBuildingAppearance()` 函数：
  - 移除旧的建筑实体
  - 创建新的建筑实体（带新的颜色和高度）
  - 更新本地建筑列表

### 2. 应用主文件 (`frontend/src/App.vue`)
- 导入 `updateBuildingAppearance` 函数
- 聊天消息处理更新逻辑：
  - 当后端返回完整建筑信息时，同步更新地图
  - 兼容旧的响应格式

## 使用示例

### 修改建筑高度
```
用户: "把这栋楼的高度改成 200"
后端: 识别 action=update_height, new_height=200
结果: 建筑实体重新渲染，高度更新为 200m
```

### 修改建筑颜色
```
用户: "把这栋楼改成蓝色"
后端: 识别 action=update_color, new_color=#0000FF
结果: 建筑颜色变为蓝色，实时显示在地图上
```

### 同时修改（需要两次聊天）
```
用户: "把这栋楼改成 150m 高"
→ 高度更新
用户: "把它改成绿色"
→ 颜色更新
```

## 数据流程

```
用户聊天消息
    ↓
前端发送 POST /api/v1/buildings/chat
    ↓
后端 LLM 服务识别意图 (update_height, update_color, etc.)
    ↓
执行数据库更新
    ↓
返回 ChatResponse { response, action, details, building }
    ↓
前端调用 updateBuildingAppearance()
    ↓
地图上的建筑实体更新（颜色、高度）
```

## 技术细节

### 建筑 ID 追踪
- 前端通过 `properties.id` 字段追踪每个建筑
- 更新时通过 ID 找到对应的实体并替换

### 颜色存储格式
- 数据库：十六进制字符串 (e.g., "#FF0000")
- Cesium：通过 `Cesium.Color.fromCssColorString()` 转换

### 响应数据格式
```json
{
  "response": "已将建筑 办公楼-001 的高度改为 200m",
  "action": "update_height",
  "details": {"new_height": 200},
  "method": "rule_based",
  "building": {
    "id": 1,
    "name": "办公楼-001",
    "height": 200,
    "color": "#FF0000",
    "usage": "办公",
    "area": 1500,
    "location": {"lon": 116.4, "lat": 39.9},
    "properties": {...},
    "created_at": "...",
    "updated_at": "..."
  }
}
```

## 测试方法

### 方法 1: 浏览器测试
1. 打开 http://localhost:5175
2. 点击地图上的建筑打开聊天对话
3. 输入消息，例如：
   - "把高度改成 300"
   - "改成蓝色"
   - "改成绿色，高度 150"（两次聊天）

### 方法 2: API 直接测试
```bash
curl -X POST http://localhost:8000/api/v1/buildings/chat \
  -H "Content-Type: application/json" \
  -d '{
    "building_id": 1,
    "message": "把高度改成 250"
  }'
```

## 未来改进

1. **支持组合操作**：同一条消息修改多个属性
2. **颜色自定义**：支持十六进制颜色输入（e.g., "改成 #FF6B6B"）
3. **动画过渡**：建筑颜色/高度变化时添加动画效果
4. **撤销功能**：记录修改历史，支持撤销操作
5. **批量修改**：同时修改多栋建筑

---

**最后更新**：2026-01-25
**状态**：✅ 已实现并测试
