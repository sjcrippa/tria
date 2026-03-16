"""TRIA - Trading Research & Intelligence Agent - FastAPI Application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.api.routes_market import router as market_router
from app.api.routes_signals import router as signals_router
from app.api.routes_analysis import router as analysis_router
from app.services.websocket import manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    print("TRIA Backend started - Database initialized")
    yield
    # Shutdown
    print("TRIA Backend shutting down")


app = FastAPI(
    title="TRIA - Trading Research & Intelligence Agent",
    description="AI-powered trading analysis system",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS - allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(market_router, prefix="/api")
app.include_router(signals_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "tria-backend"}


# WebSocket endpoints
@app.websocket("/ws/{channel}")
async def websocket_endpoint(websocket: WebSocket, channel: str):
    await manager.connect(websocket, channel)
    try:
        while True:
            data = await websocket.receive_text()
            # Echo back for now; will handle commands later
            await manager.send_personal(websocket, {"type": "ack", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket, channel)
