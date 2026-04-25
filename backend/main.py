from __future__ import annotations

from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.services.mock_feed import load_alerts, load_feed
from backend.services.nlp_engine import engine


class TextRequest(BaseModel):
    text: str = Field(..., min_length=5)


class LogRequest(BaseModel):
    logs: str = Field(..., min_length=5)


class RecommendationRequest(BaseModel):
    threat_type: str
    severity: str


app = FastAPI(
    title="CyberThreat AI API",
    description="NLP-based cybersecurity threat intelligence and log analysis APIs.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "CyberThreat AI backend is running."}


@app.post("/analyze")
def analyze_text(payload: TextRequest) -> dict[str, Any]:
    return engine.analyze(payload.text)


@app.post("/logs")
def analyze_logs(payload: LogRequest) -> dict[str, Any]:
    return engine.analyze_logs(payload.logs)


@app.post("/recommend")
def recommend(payload: RecommendationRequest) -> dict[str, Any]:
    return {"recommendations": engine.recommendations(payload.threat_type, payload.severity)}


@app.get("/feed")
def feed() -> dict[str, Any]:
    feed_items = []
    for item in load_feed():
        analysis = engine.analyze(item["content"])
        feed_items.append(
            {
                "id": item["id"],
                "title": item["title"],
                "source": item["source"],
                "published_at": item["published_at"],
                "summary": analysis["summary"],
                "threat_type": analysis["threat_type"],
                "severity": analysis["severity"],
                "risk_score": analysis["risk_score"],
            }
        )
    return {"items": feed_items}


@app.get("/alerts")
def alerts() -> dict[str, Any]:
    base_alerts = load_alerts()
    enriched = []
    for alert in base_alerts:
        analysis = engine.analyze(alert["description"])
        enriched.append({**alert, **analysis})
    return {"items": enriched}


@app.post("/chat")
def chat(payload: TextRequest) -> dict[str, str]:
    return engine.chat(payload.text)
