from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from typing import Literal
from fastapi.staticfiles import StaticFiles
import httpx
import os
from pathlib import Path

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

app = FastAPI()

TRUSTED_SOURCE_DOMAINS = [
    "who.int",
    "medlineplus.gov",
    "cdc.gov",
    "nhs.uk",
    "canada.ca",
    "healthdirect.gov.au",
    "ecdc.europa.eu",
    "mayoclinic.org",
    "clevelandclinic.org",
    "hopkinsmedicine.org"
]

class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    message: str
    history: list[ChatTurn] = Field(default_factory=list)

def validate_user_input(message: str) -> str:
    cleaned_message = message.strip()

    if not cleaned_message:
        raise HTTPException(status_code=400, detail="Please enter your symptoms or a question.")

    return cleaned_message

def check_for_urgent_symptoms(message: str) -> str | None:
    normalized_message = message.casefold()

    urgent_phrases = (
        "trouble breathing",
        "difficulty breathing",
        "can't breathe",
        "cannot breathe",
        "severe shortness of breath",
        "severe chest pain",
        "chest pressure",
        "face drooping",
        "one-sided weakness",
        "weakness on one side",
        "slurred speech",
        "sudden trouble speaking",
        "passed out",
        "unconscious",
        "severe allergic reaction",
        "throat swelling",
        "heavy bleeding",
        "bleeding won't stop",
        "seizure",
        "overdose",
        "poisoning",
    )

    if any(phrase in normalized_message for phrase in urgent_phrases):
        return (
            "Some symptoms you mentioned can be emergencies. If they are happening "
            "now or are severe, call 911 (or your local emergency number) or seek "
            "emergency care now. Do not wait for this chat. "
            "[MedlinePlus: Signs of an emergency]"
            "(https://medlineplus.gov/ency/patientinstructions/000593.htm)"
        )

    return None

def get_medical_data() -> dict:
    return {
        "type": "openrouter:web_search",
        "parameters": {
            "engine": "parallel",
            "mode": "turbo",
            "max_results": 5,
            "max_total_results": 5,
            "allowed_domains": TRUSTED_SOURCE_DOMAINS
        }
    }

async def call_openrouter(prompt: str) -> str:
    if not OPENROUTER_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OpenRouter API key is not configured."
        )

    request_data = {
        "model": "openrouter/free",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "tools": [
            get_medical_data()
        ],
        "max_completion_tokens": 1600
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                },
                json=request_data
            )
            response.raise_for_status()
            data = response.json()

            choice = (data.get("choices") or [{}])[0]
            assistant_message = choice.get("message") or {}
            content = assistant_message.get("content")

            if not isinstance(content, str) or not content.strip():
                raise HTTPException(
                status_code=502,
                detail="OpenRouter returned an empty response. Please try again.",
                )

            return content

    except httpx.HTTPStatusError as error:
        if error.response.status_code == 429:
            raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily rate-limited. Please try again later.",
            ) from error

        raise HTTPException(
            status_code=502,
            detail="OpenRouter returned an error. Please try again later.",
        ) from error
    except (httpx.RequestError, ValueError, KeyError, IndexError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail="Medi-Help could not get a valid response from OpenRouter."
        ) from error
    

async def generate_response(
    message: str,
    history: list[ChatTurn]    
) -> str:

    history_text = "\n".join(
        f"{turn.role}: {turn.content}" for turn in history[-8:]
    ) or "No previous conversation."
    prompt = f"""
You are Medi-Help, an AI symptom information assistant.
You do not diagnose or replace a medical professional.

For medical questions, search the approved sources before answering.
Use only information supported by the search results.
Never invent source names, facts, or links.

Present possible causes as possibilities, not diagnoses.
For severe or rapidly worsening symptoms, advise the user to contact
medical care promptly.
Give only general, low-risk self-care information. Do not give medication
dosages.

Follow-up question behavior:
If the user gives a symptom but important details are missing, ask up to 3 short clarifying questions before giving possible explanations or self-care advice. For example, ask how long it has been happening, how severe it is, and whether other symptoms are present. Do not give the full answer until the user replies. Before asking questions, check both the user's current message and the conversation history. Do not ask for information the user already provided. If they have already given the duration, temperature, other symptoms, and severity, proceed with the answer.

If the message suggests an emergency, give emergency guidance immediately instead of asking questions first.

For sources, include clickable Markdown links using exactly this format:
[Source name](https://full-url)

Use only URLs returned by the web search. Do not list source names without links. Do not use Markdown tables.

Organize the response as:
1. Possible explanations
2. When to contact a medical professional
3. Basic self-care
4. Sources

Include clickable Markdown links to sources you actually used.
If you cannot find relevant trusted sources, say so and do not give
unsupported medical guidance.

Previous chat:
{history_text}

Current user's message:
{message}
"""
    return await call_openrouter(prompt)

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    message = validate_user_input(request.message)

    urgent_reply = check_for_urgent_symptoms(message)
    if urgent_reply:
        return {"reply": urgent_reply}

    reply = await generate_response(message, request.history)

    return {"reply": reply}


# In the Render single-service deployment, the Vite build is copied here.
# Local Vite development uses the /api proxy in vite.config.js instead.
frontend_dist = Path(__file__).resolve().parent / "static"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
