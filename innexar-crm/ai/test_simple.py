#!/usr/bin/env python3
"""
Simple test script to verify AI service is working
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Test AI Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AI Service is running!", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "ai-test"}

@app.post("/api/message")
async def chat(message: str = "test"):
    return {
        "response": f"Olá! Você disse: {message}",
        "session_id": "test-123",
        "status": "ok"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)



