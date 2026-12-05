from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import httpx

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

def validate_user_input(message: str) -> str:
    cleaned_message = message.strip()

    if not cleaned_message:
        raise HTTPException(status_code=400, detail="Please enter your symptoms or a question.")

    return cleaned_message

def check_for_urgent_symptoms(message: str):
    pass

def get_medical_data(message: str):
    pass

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
        "max_tokens": 400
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

        return data["choices"][0]["message"]["content"]

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail="OpenRouter returned an error. Check the key, model access, or account limits."
        ) from error
    except (httpx.RequestError, ValueError, KeyError, IndexError, TypeError) as error:
        raise HTTPException(
            status_code=502,
            detail="Medi-Help could not get a valid response from OpenRouter."
        ) from error
    

async def generate_response(message: str, medical_data) -> str:
    if medical_data:
        source_context = str(medical_data)
    else:
        source_context = "No verified medical sources have been retrieved yet."

    prompt = f"""
You are Medi-Help, an AI symptom information assistant.
You do not diagnose or replace a medical professional.

Use only the medical source information provided below for medical facts.
Never invent source names or links.

If no verified source information is provided, tell the user that source lookup
is not ready yet. Do not suggest possible causes or self-care without sources.
If the user describes severe or rapidly worsening symptoms, advise them to
contact medical care promptly.

When verified sources are available, organize the response as:
1. Possible explanations
2. When to contact a medical professional
3. Basic self-care
4. Sources

User's message:
{message}

Medical source information:
{source_context}
"""

    return await call_openrouter(prompt)

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    message = validate_user_input(request.message)

    medical_data = await get_medical_data(message)
    response = await generate_response(message, medical_data)

    return {"reply": response}