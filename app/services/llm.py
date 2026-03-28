from openai import AsyncOpenAI
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.message import Message

client = AsyncOpenAI(
    api_key=settings.groq_api_key,
    base_url="https://api.groq.com/openai/v1",
)

model_name = "llama-3.1-8b-instant"


class SessionTitle(BaseModel):
    title: str



title_generation_prompt = """
You are an AI tasked with generating a short, factual label for a chat conversation sidebar. 
Summarize the specific topic or intent of the user's message. 
Do not make it sound dramatic or like a book title. Be direct and practical.

Rules:
1. Maximum of 5 words.
2. Output ONLY the title text, nothing else.
3. No quotation marks or punctuation at the end.

Examples:
Input: How do I center a div in CSS?
Output: Centering a Div in CSS

Input: What are the main causes of World War 1?
Output: Causes of World War 1

Input: How old was albert einstein before he died?
Output: Einstein's Age at Death
"""


async def generate_session_title(initial_message: str) -> str:
    response = await client.chat.completions.create(
        model=model_name,
        messages=[
            {
                "role": "system",
                "content": title_generation_prompt
            },
            {
                "role": "user",
                "content": f"Initial Message:\n\n{initial_message}",
            },
        ],
        max_tokens=10,
        # temperature=0.3, # Only lower this once you've shown them that it gets too creative 
    )

    title = response.choices[0].message.content.strip()
    return title


async def generate_response_stream(
    user_message: str,
    document_context: str,
    chat_history: list[Message],
):
    system_prompt = (
        "You are a helpful AI assistant. Answer the user's question using ONLY "
        "the information provided in the document text below.\n\n"
        f"--- DOCUMENT TEXT ---\n{document_context}\n--- END DOCUMENT TEXT ---"
    )

    messages_payload = [
        {"role": "system", "content": system_prompt}
    ]


    for msg in chat_history:
        messages_payload.append({
            "role": msg.role,
            "content": msg.content
        })

    messages_payload.append({
        "role": "user",
        "content": user_message
    })

    stream = await client.chat.completions.create(
        messages=messages_payload,
        model=model_name,
        stream=True,
    )

    async for chunk in stream:
        chunk_message = chunk.choices[0].delta.content
        if chunk_message:
            yield chunk_message