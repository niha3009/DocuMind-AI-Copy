
from google import genai
from google.genai import types

from app.core.config import settings


def generate_answer(question: str, context: str) -> str:

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is not configured")

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if not context.strip():
        raise ValueError("Context cannot be empty")

    client = genai.Client(
        api_key=settings.GEMINI_API_KEY
    )

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=f"""
Document Context:
{context}

User Question:
{question}

Answer the question using only the provided document context.
Do not invent information.
If the answer is not available in the context,
clearly say that the document does not contain the answer.
""",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You are DocuMind AI, a document "
                "question-answering assistant."
            ),
            temperature=0.2
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text
