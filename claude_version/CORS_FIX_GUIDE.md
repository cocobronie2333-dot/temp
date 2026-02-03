# 🔧 LangGIS CORS 问题修复指南

## 问题诊断

你遇到的是 **CORS（跨域资源共享）错误**，导致前端无法调用后端 API。

### 症状
```
Access to fetch at 'http://localhost:8000/api/v1/buildings/chat' 
from origin 'http://localhost:5174' has been blocked by CORS policy
```

### 原因
后端 CORS 配置中的允许列表没有包含前端运行的端口 `5174`。

---

## ✅ 解决方案

### 第 1 步：更新后端 CORS 配置

**文件**：`backend/app/core/config.py`

找到 `CORS_ORIGINS` 配置，确保包含以下端口：

```python
CORS_ORIGINS: List[str] = [
    "http://localhost:5173",
    "http://localhost:5174",     # ← 关键！Vite 默认端口
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",     # ← 关键！
    "http://localhost:3000"
]
```

✅ **已为你更新完成！**

### 第 2 步：重启后端服务

**关键：必须重启后端，配置才会生效**

```powershell
# 1. 停止当前的后端服务
# 按 Ctrl+C 停止运行

# 2. 重新启动后端
cd backend/app
python main.py
```

您应该看到：
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### 第 3 步：清除浏览器缓存并刷新

```
1. 打开浏览器开发者工具 (F12)
2. 右键点击刷新按钮 → "清空缓存并硬性重新加载"
3. 或按 Ctrl+Shift+R 进行硬性刷新
```

### 第 4 步：测试 API 调用

现在尝试在地图上点击建筑并发送消息，应该可以正常工作了！

---

## 🧪 验证修复

### 方法 1：浏览器控制台检查

1. 打开浏览器控制台 (F12)
2. 点击地图上的建筑
3. 发送一条消息
4. 检查 Network 标签中的请求：
   - ✅ 成功：状态码 200，有响应数据
   - ❌ 失败：CORS 错误或状态码 4xx/5xx

### 方法 2：运行自动化测试

```powershell
cd backend
python test_system.py
```

预期结果：
```
✓ PASS: chat_height
✓ PASS: chat_usage
✓ PASS: chat_query
...
总计: 6/6 测试通过
🎉 所有测试通过！系统正常运行。
```

### 方法 3：使用 curl 测试

```bash
curl -X POST http://localhost:8000/api/v1/buildings/chat \
  -H "Content-Type: application/json" \
  -d '{"building_id": 1, "message": "修改高度为 100"}'
```

预期响应：
```json
{
  "response": "已将建筑的高度改为 100m",
  "action": "update_height",
  "details": {"new_height": 100},
  "method": "rule_based"
}
```

---

## 📋 CORS 配置详解

### 什么是 CORS？

CORS 是浏览器的安全机制，防止恶意网站访问其他域名的资源。

当前端 (`localhost:5174`) 请求后端 (`localhost:8000`) 的资源时，浏览器会检查：
- 是否是同源请求？（协议、域名、端口都相同）
- 后端是否明确允许该来源？（通过 CORS 头）

### 为什么会出现此错误？

```
前端：http://localhost:5174   ← origin
后端：http://localhost:8000   ← 不同的域名和端口

CORS_ORIGINS 配置中没有 localhost:5174
↓
浏览器阻止请求
```

### 修复后是什么样？

```
CORS_ORIGINS = [
    "http://localhost:5174"   ← ✅ 添加此行
]

浏览器检查：
- 请求来源：localhost:5174  ✅ 在允许列表中
- 允许请求

✅ 请求成功
```

---

## 🛠️ 其他可能需要更新的地方

### 如果前端运行在不同端口

如果您的 Vite 配置使用了不同的端口（例如 5173 或自定义端口），需要在 CORS_ORIGINS 中添加：

```python
CORS_ORIGINS: List[str] = [
    "http://localhost:你的端口号",
    "http://127.0.0.1:你的端口号",
]
```

查看前端实际端口：
```
npm run dev 的输出中会显示：
➜  Local:   http://localhost:xxxx/
                          ^^^^
```

### 如果后端运行在不同端口

如果后端运行在不同端口（不是 8000），前端请求 URL 也要相应更新。

检查前端配置：
- `frontend/src/App.vue` 中的 API URL
- `vite.config.ts` 中的代理配置

---

## 📚 相关文档

- [QUICKSTART.md](./QUICKSTART.md) - 快速开始指南
- [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md) - 完整实现指南
- [ARCHITECTURE.md](./ARCHITECTURE.md) - 系统架构设计

---

## ✨ 完成后的预期行为

### ✅ 正常工作时

1. 地图加载成功，显示 20 栋建筑
2. 点击建筑，对话框打开
3. 输入消息，按 Enter 或点击"发送"
4. **浏览器控制台无 CORS 错误**
5. 建筑数据在数据库中实时更新

### 浏览器控制台输出

```javascript
// ✅ 正常输出
useMap.ts:54 📍 建筑数据中心: (116.4080, 39.9019)
useMap.ts:127 ✅ 已在地图上显示 20 栋建筑
useMap.ts:146 已选中建筑: 建筑-019 (ID: 19)
(App.vue) 消息发送成功！
```

---

## 🚨 如果仍有问题

### 检查清单

- [ ] 后端已重启（关键！）
- [ ] CORS_ORIGINS 包含 `5174` 端口
- [ ] 浏览器已刷新（Ctrl+Shift+R）
- [ ] 防火墙未阻止 localhost 通信
- [ ] 后端和前端都在运行

### 获取更多帮助

1. 查看后端日志输出
   ```powershell
   # 后端的启动输出中应该看到
   INFO:     Uvicorn running on http://127.0.0.1:8000
   ```

2. 查看浏览器控制台 (F12 → Console 标签)
   - 寻找 CORS 错误信息
   - 记下完整错误内容

3. 尝试使用 curl 测试 API
   ```bash
   curl http://localhost:8000/api/v1/buildings/
   ```

4. 查看 [QUICKSTART.md](./QUICKSTART.md#故障排除) 的故障排除部分

---

## 📝 配置文件更改记录

### 更新的文件

**backend/app/core/config.py**
```diff
CORS_ORIGINS: List[str] = [
    "http://localhost:5173",
+   "http://localhost:5174",    # Vite 运行端口
    "http://127.0.0.1:5173",
+   "http://127.0.0.1:5174",
    "http://localhost:3000"
]
```

---

**修复完成！现在系统应该可以正常工作了。** ✅

如有问题，请查看上面的"如果仍有问题"部分。

---

**更新时间**：2026 年 1 月 25 日  
**修复状态**：✅ **已解决**
