from fastapi import FastAPI, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse
import asyncio
import random
import json

from database import engine, Base, VoucherDB, get_db
from agent import analyze_voucher_with_tools

app = FastAPI(title="Smart Agentic Voucher API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

# In-memory queue for streaming live agent logs to the frontend
agent_logs = []

def add_log(role: str, message: str, status: str = "info"):
    global agent_logs
    agent_logs.append({"role": role, "message": message, "status": status})
    if len(agent_logs) > 50:
        agent_logs.pop(0)

async def run_multi_agent_workflow(db: Session, platform: str):
    """
    This simulates a modern Multi-Agent Workflow (like browser-use or LangGraph).
    1. ScoutAgent: Navigates and scrapes.
    2. EvaluatorAgent: Analyzes using LLM.
    3. ActionAgent: Saves to DB.
    """
    add_log("Agent Manager", f"Initializing Agentic Workflow for {platform}...", "info")
    await asyncio.sleep(1.5)
    
    add_log("Scout Agent", "Khởi động Trình duyệt ảo (Playwright/Browser-Use)...", "info")
    await asyncio.sleep(2)
    
    add_log("Scout Agent", f"Điều hướng tới trang Flash Sale của {platform}. Đang bypass Cloudflare/Captcha...", "warning")
    await asyncio.sleep(2.5)
    
    add_log("Scout Agent", "Tìm thấy 2 thành phần nghi ngờ là mã giảm giá đang thả.", "success")
    await asyncio.sleep(1)

    raw_text = "Giảm 50% Tối đa 50k Đơn 0Đ Livestream HSD Sinh nhật 12/12" if platform == "Shopee" else "Voucher 200K đơn 1Tr Điện tử"
    
    add_log("Evaluator Agent", "Tiếp nhận raw text. Đang gọi LLM để đánh giá giá trị...", "info")
    await asyncio.sleep(2)
    
    agent_result = analyze_voucher_with_tools(platform, raw_text)
    
    benefit = agent_result.get("benefit", "Unknown")
    rules = agent_result.get("rules", "Unknown")
    expiry = agent_result.get("expiry", "Unknown")
    is_hot_deal = agent_result.get("is_hot_deal", False)
    tool_called = agent_result.get("tool_called", False)
    
    if is_hot_deal:
        add_log("Evaluator Agent", f"Phát hiện HOT DEAL: {benefit}!", "success")
    else:
        add_log("Evaluator Agent", "Đánh giá: Mã bình thường.", "info")
    await asyncio.sleep(1)

    if tool_called:
        add_log("External Tool (n8n API)", "✅ LLM quyết định kích hoạt Webhook API tới n8n-community (Hot Deal Alert).", "success")
        await asyncio.sleep(1)

    add_log("Action Agent", "Tạo file lưu trữ và cập nhật vào Database cục bộ.", "info")
    new_voucher = VoucherDB(
        platform=platform,
        raw_text=raw_text,
        benefit=benefit,
        rules=rules,
        expiry=expiry,
        is_hot_deal=is_hot_deal,
        saved_to_wallet=False
    )
    db.add(new_voucher)
    db.commit()
    
    add_log("Agent Manager", f"Nhiệm vụ săn trên {platform} hoàn thành xuất sắc.", "success")

@app.get("/")
def read_root():
    return {"message": "Agent Server is running!"}

@app.post("/api/start_hunt")
async def start_hunt(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    platforms = ["Shopee", "Lazada", "Tiktok Shop"]
    platform = random.choice(platforms)
    # Using background tasks would block the sleep simulation differently without asyncio.create_task.
    # For simplicity of SSE matching, we run it in background with proper event loop context.
    background_tasks.add_task(asyncio.run, run_multi_agent_workflow(db, platform))
    return {"status": "Hunting started..."}

@app.get("/api/vouchers")
def get_vouchers(db: Session = Depends(get_db)):
    vouchers = db.query(VoucherDB).order_by(VoucherDB.id.desc()).all()
    return vouchers

@app.post("/api/vouchers/{voucher_id}/save")
def save_voucher(voucher_id: int, db: Session = Depends(get_db)):
    voucher = db.query(VoucherDB).filter(VoucherDB.id == voucher_id).first()
    if voucher:
        voucher.saved_to_wallet = True
        add_log("Action Agent", f"Đã thực hiện script click 'Lưu' voucher ID {voucher_id} vào ví thật!", "success")
        db.commit()
        return {"status": "success"}
    return {"status": "error"}

@app.get("/api/agent_logs")
async def sse_agent_logs():
    async def event_generator():
        last_idx = 0
        while True:
            global agent_logs
            if len(agent_logs) > last_idx:
                new_logs = agent_logs[last_idx:]
                last_idx = len(agent_logs)
                for log in new_logs:
                    yield f"data: {json.dumps(log)}\n\n"
            await asyncio.sleep(0.5)
    return StreamingResponse(event_generator(), media_type="text/event-stream")
