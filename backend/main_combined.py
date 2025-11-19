# backend/main_combined.py
import os
from typing import Dict, Any

import httpx
from fastapi import FastAPI, Request, Body, Response
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

PAPER_API_BASE = os.getenv("PAPER_API_BASE", "http://127.0.0.1:8012")

ALLOWED_ORIGINS = [
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:5173", "http://127.0.0.1:5173",
    "http://localhost:9000", "http://127.0.0.1:9000",
]

app = FastAPI(title="Unified API Gateway", version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- helper proxy utils ---
HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade"
}

def _filt(h: Dict[str, str]):
    return {k: v for k, v in h.items() if k.lower() not in HOP}

async def _proxy(req: Request, base: str, suffix: str) -> Response:
    url = httpx.URL(base).join(suffix)
    q = req.url.query
    headers = dict(req.headers)
    headers.pop("host", None)
    body = await req.body()
    timeout = httpx.Timeout(60.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.request(
            req.method,
            str(url) + (f"?{q}" if q else ""),
            content=body,
            headers=headers
        )
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=_filt(resp.headers),
        media_type=resp.headers.get("content-type")
    )

async def _proxy_json(req: Request, base: str, suffix: str, payload: Dict[str, Any]) -> Response:
    url = httpx.URL(base).join(suffix)
    headers = dict(req.headers)
    headers.pop("host", None)
    timeout = httpx.Timeout(60.0, connect=30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(str(url), json=payload, headers=headers)
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=_filt(resp.headers),
        media_type=resp.headers.get("content-type")
    )

# --- health ---
@app.get("/health")
def health():
    return {"ok": True, "paper": PAPER_API_BASE}

# --- explicit “nice” routes for Swagger on port 9000 ---
@app.post("/paper/generate")
async def proxy_paper_generate(req: Request, body: Dict[str, Any] = Body(...)):
    return await _proxy_json(req, PAPER_API_BASE.rstrip("/") + "/", "paper/generate", body)

@app.get("/paper/{path:path}")
async def proxy_paper_get(req: Request, path: str):
    return await _proxy(req, PAPER_API_BASE.rstrip("/") + "/paper/", path)

@app.post("/practice/generate")
async def proxy_practice_generate(req: Request, body: Dict[str, Any] = Body(...)):
    return await _proxy_json(req, PAPER_API_BASE.rstrip("/") + "/", "practice/generate", body)

# topics / progress / checking
@app.get("/topics/list")
async def proxy_topics_list(req: Request):
    return await _proxy(req, PAPER_API_BASE.rstrip("/") + "/", "topics/list")

@app.post("/check")
async def proxy_check(req: Request, body: Dict[str, Any] = Body(...)):
    return await _proxy_json(req, PAPER_API_BASE.rstrip("/") + "/", "check", body)

@app.post("/attempts/log")
async def proxy_attempts_log(req: Request, body: Dict[str, Any] = Body(...)):
    return await _proxy_json(req, PAPER_API_BASE.rstrip("/") + "/attempts/", "log", body)

@app.get("/progress/{user_id}")
async def proxy_progress(req: Request, user_id: int):
    return await _proxy(req, PAPER_API_BASE.rstrip("/") + "/progress/", str(user_id))

# static passthrough (diagrams)
@app.get("/static/{path:path}")
async def proxy_static(req: Request, path: str):
    return await _proxy(req, PAPER_API_BASE.rstrip("/") + "/static/", path)

if __name__ == "__main__":
    uvicorn.run("main_combined:app", host="127.0.0.1", port=int(os.getenv("PORT", "9000")), reload=True)
