import hashlib
import logging
import os
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import bot

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
BASE_URL = os.getenv("RENDER_EXTERNAL_URL", "")  # يضيفه Render تلقائيًا
SECRET = hashlib.sha256(TOKEN.encode()).hexdigest()
log = logging.getLogger("uvicorn.error")


async def telegram(method: str, payload: dict) -> None:
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(f"https://api.telegram.org/bot{TOKEN}/{method}", json=payload)
        if not r.json().get("ok"):
            log.error("Telegram %s failed: %s", method, r.text)
    except (httpx.HTTPError, ValueError) as e:
        log.error("Telegram %s failed: %s", method, type(e).__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if TOKEN and BASE_URL:
        await telegram("setWebhook", {"url": f"{BASE_URL}/webhook", "secret_token": SECRET})
    yield


app = FastAPI(lifespan=lifespan)


class Chat(BaseModel):
    session: str = Field(max_length=64)
    message: str = Field(min_length=1, max_length=1000)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/api/chat")
def chat(body: Chat):
    return {"reply": bot.reply(f"web:{body.session}", body.message)}


@app.post("/webhook")
async def webhook(request: Request, x_telegram_bot_api_secret_token: str = Header("")):
    if not TOKEN or x_telegram_bot_api_secret_token != SECRET:
        raise HTTPException(status_code=403)
    message = (await request.json()).get("message") or {}
    text = message.get("text")
    if text:
        chat_id = message["chat"]["id"]
        await telegram("sendMessage", {
            "chat_id": chat_id,
            "text": bot.reply(f"tg:{chat_id}", text),
            "reply_markup": {"keyboard": [bot.BUTTONS], "resize_keyboard": True},
        })
    return {"ok": True}
