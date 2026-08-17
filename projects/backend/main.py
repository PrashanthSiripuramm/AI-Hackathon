import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database.db import init_db
from backend.api import registration_routes, chat_routes, admin_routes

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize DB schema & default admin
    await init_db()
    yield

app = FastAPI(
    title="Innovate AI Hackathon API",
    description="Official REST API & RAG Rulebook Chatbot engine for Innovate AI Hackathon",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for cross-origin frontend support
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(registration_routes.router)
app.include_router(chat_routes.router)
app.include_router(admin_routes.router)

# Mount Frontend static files
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

@app.get("/")
async def root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Innovate AI Hackathon API is running"}
