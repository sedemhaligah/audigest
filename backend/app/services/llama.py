from openai import OpenAI
import os

BASE_URL = os.getenv("MYLAB_BASE_URL", "https://models.mylab.th-luebeck.dev/v1")
API_KEY  = os.getenv("MYLAB_API_KEY", "dummy_key")

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

async def translate_text(text: str, target_language: str) -> str:
    resp = client.chat.completions.create(
        model="llama-33-70b",
        messages=[
            {"role": "system", "content": f"You are a professional translator. When the user sends text, translate it exactly and accurately into {target_language}. Only return the translated text, without explanation."},
            {"role": "user", "content": text},
        ],
        max_tokens=1024,
    )
    return resp.choices[0].message.content.strip()

async def summarize_text(text: str) -> str:
    resp = client.chat.completions.create(
        model="llama-33-70b",
        messages=[
            {"role": "system", "content": "You are a helpful assistant who summarizes text clearly. Summarize the user’s text into its key ideas and context, avoiding repetition and trivial details, using clear professional language (bullet points for longer text, 1–2 sentences if short, preserving technical terms where needed)."},
            {"role": "user", "content": text},
        ],
        max_tokens=512,
    )
    return resp.choices[0].message.content.strip()
