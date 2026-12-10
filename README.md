Author: Steven Peltier  
Date: 12/06/28  
AI tool: ChatGPT

ChatGPT helped me update the React chat request and error handling, connect the frontend to the FastAPI backend, and configure the Docker and Render files to deploy them as one service.

# Medi-Help

An educational symptom information chatbot built with React and FastAPI. The React site and API are served by one Render web service, so chat requests use the same origin and do not rely on browser CORS settings.

Medi-Help does not diagnose or provide medical advice. AI responses may be inaccurate. Seek medical help promptly for severe or rapidly worsening symptoms. Do not enter identifying details; messages and recent chat history are sent to OpenRouter.

## Deploy to Render

1. Create a Render Blueprint from this repository using `render.yaml` (or create a Docker Web Service with the included `Dockerfile`).
2. In the service's Environment settings, add `OPENROUTER_API_KEY` and paste your key there. Never put the key in React, GitHub, or this README.
3. Deploy. The service serves the app at `/`, the chat API at `/api/chat`, health at `/api/health`, and FastAPI docs at `/docs`.

The free OpenRouter model router can be rate-limited or temporarily unavailable. If that happens, retry later. Do not enter real identifying or sensitive health details in this class demo.

## Run locally

Requirements: Node.js 22+, Python 3.11+, and an OpenRouter API key.

Install frontend dependencies from the repository root:

```bash
npm ci
```

In one terminal, create and activate a Python virtual environment inside `backend`, install dependencies, set `OPENROUTER_API_KEY`, and start FastAPI:

```bash
cd backend
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:OPENROUTER_API_KEY="your-key"
uvicorn main:app --reload
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY="your-key"
uvicorn main:app --reload
```

In a second terminal, from the repository root, run:

```bash
npm run dev
```

Open the Vite URL shown in the terminal (usually `http://localhost:5173`). Vite proxies `/api` requests to FastAPI on port 8000.

Demo: https://www.youtube.com/watch?v=7Y5iPLCcybU
Walkthrough: https://www.youtube.com/watch?v=m0V2aIQMECE

Status: Ready for review