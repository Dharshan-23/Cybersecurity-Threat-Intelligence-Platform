# CyberThreat AI - NLP-Based Cybersecurity Threat Intelligence Platform

CyberThreat AI is a full-stack web application that uses NLP to analyze cybersecurity text, classify threats, summarize incidents, detect severity, explain why a threat was flagged, and recommend defensive actions through a dark SOC-style dashboard.

## Description

This platform is designed to simulate a modern cybersecurity threat intelligence workflow. Users can analyze suspicious emails, news reports, and security logs, view a live threat feed, review alerts with recommendations, and interact with a chatbot assistant for quick explanations and triage support.

## Features

- Dark-themed SOC dashboard with charts, alerts, and attack distribution
- NLP-based threat classification for phishing, malware, ransomware, credential attacks, and more
- Severity detection with confidence score and risk score out of 100
- Explainable AI output with highlighted evidence and matched keywords
- Log analyzer for suspicious lines, anomaly reasoning, and threat mapping
- Live threat feed powered by sample intelligence data
- Alert cards with recommended mitigation actions
- Chatbot assistant for threat-related questions

## Tech Stack

- Frontend: React + Vite
- Backend: FastAPI
- NLP: Python rule-based analysis with keyword extraction and summarization
- Charts: Recharts

## Folder Structure

```text
frontend/   React dashboard UI
backend/    FastAPI backend and NLP services
models/     Threat taxonomy and classification rules
data/       Sample feed data and alert data
api/        Sample API request file
```

## How To Run

### 1. Clone the repository

```bash
git clone https://github.com/Dharshan-23/Cybersecurity-Threat-Intelligence-Platform.git
cd Cybersecurity-Threat-Intelligence-Platform
```

### 2. Start the backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

The backend will run at `http://127.0.0.1:8000`

API docs are available at `http://127.0.0.1:8000/docs`

### 3. Start the frontend

Open a new terminal and run:

```bash
cd frontend
npm install
npm run dev
```

The frontend will run at `http://localhost:5173`

## Requirements

- Node.js 18+
- Python 3.10+
- pip

## Sample API Endpoints

- `POST /analyze` -> Analyze free text for threat type, severity, summary, confidence, and explainability
- `POST /logs` -> Analyze pasted or uploaded logs for suspicious entries
- `POST /recommend` -> Return suggested defensive actions
- `GET /feed` -> Return sample cybersecurity threat news
- `GET /alerts` -> Return enriched alert cards
- `POST /chat` -> Return chatbot assistant responses

## Notes

- The frontend is configured to call the backend locally during development.
- Sample data is included so the platform works without external APIs.
- If `uvicorn` is not recognized on your machine, run `python -m uvicorn main:app --reload` instead.
