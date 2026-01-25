import os
import json
import uuid
import requests
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

class QwenAgent:
    def __init__(self):
        # 模拟 Assistant ID
        self.assistant_id = f"asst_{uuid.uuid4().hex[:8]}"
        self.config = self._load_config()

    def _load_config(self):
        cfg_path = os.path.join(os.path.dirname(__file__), "aliyun_config.json")
        if os.path.exists(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"api_key": "", "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-turbo"}

    def call_model(self, prompt: str):
        url = f"{self.config.get('base_url')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.get('api_key')}"
        }
        body = {
            "model": self.config.get("model"),
            "messages": [{"role": "user", "content": prompt}]
        }
        resp = requests.post(url, headers=headers, json=body, timeout=30)
        return resp.json()

# 初始化 App
app = FastAPI()
agent = QwenAgent()

# 允许跨域（重要！）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 路由定义 ---

@app.get("/health")
async def health_check():
    """修复 ConfigForm.tsx 报的 404 错误"""
    return {
        "status": "healthy",
        "assistant_id": agent.assistant_id,
        "service": "Qwen-Agent-Coder"
    }

@app.post("/chat")
async def chat_endpoint(request: Request):
    """处理前端的对话请求"""
    try:
        data = await request.json()
        prompt = data.get("prompt") or data.get("content") or "Hello"
        result = agent.call_model(prompt)
        return {
            "assistant_id": agent.assistant_id,
            "response": result
        }
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == "__main__":
    PORT = 8099
    print("\n" + "="*50)
    print(f"🤖 Agent 状态: 已在线 (Running)")
    print(f"🆔 Assistant ID: {agent.assistant_id}")
    print(f"🔗 API Base URL: http://127.0.0.1:{PORT}")
    print(f"✅ Health Check: http://127.0.0.1:{PORT}/health")
    print("="*50 + "\n")

    uvicorn.run(app, host="127.0.0.1", port=PORT)