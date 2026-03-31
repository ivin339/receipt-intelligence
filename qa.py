import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=api_key)
MODEL  = "llama-3.3-70b-versatile"   # fast, free, very capable


def answer(question: str, receipts: list) -> str:
    """Answer a natural language question grounded in extracted receipt data."""
    context = "\n\n".join(
        f"Receipt {r['id']} ({r.get('timestamp', '')}):\n" +
        "\n".join(
            f"  {k}: {v}" for k, v in r.items()
            if k not in ("id", "timestamp")
        )
        for r in receipts
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a receipt assistant. "
                    "Answer ONLY using the receipt data provided. "
                    'If the answer is not in the data, say "Not found in receipts." '
                    "Be concise and factual."
                )
            },
            {
                "role": "user",
                "content": f"RECEIPT DATA:\n{context}\n\nQUESTION: {question}"
            }
        ],
        temperature=0.1,    # low temp = factual, consistent answers
        max_tokens=512,
    )

    return response.choices[0].message.content.strip()