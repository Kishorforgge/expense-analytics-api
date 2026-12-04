
from urllib import response

from google import genai
from google.genai import types
from datetime import date
from app.core.config import settings

client = genai.Client(
    api_key=settings.GEMINI_API_KEY,
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(
            attempts=3,
            initial_delay=1.0,
            exp_base=2.0,
            max_delay=8.0,
            jitter=1.0,
            http_status_codes=[408, 429, 500, 502, 503, 504],
        )
    ),
)
async def ask_gemini(prompt: str) -> str:
    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or ""

from app.schemas.ai_expense import AIExpenseExtraction


async def extract_expense(user_input: str) -> AIExpenseExtraction:
    today = date.today().isoformat()
    response = await client.aio.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"""
        Extract expense details from this user input.

        User input: {user_input}

        Rules:
        - Extract the amount.
        - Identify the category.
        - Provide a short description.
        - Interpret relative dates using today's date: {today}.
        - Never invent missing information.
        """,
        config={
            "response_mime_type": "application/json",
            "response_schema": AIExpenseExtraction,
        },
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return AIExpenseExtraction.model_validate_json(response.text)