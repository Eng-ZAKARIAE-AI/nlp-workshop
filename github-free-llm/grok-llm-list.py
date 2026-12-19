import os
from dotenv import load_dotenv
from groq import Groq

# Capability ranking from strongest general/reasoning LLMs down to lightweight & specialized models
MODEL_RANKING = [
    "openai/gpt-oss-120b",
    "minimaxai/minimax-m2.7",
    "meta-models/muse-spark-open",
    "llama-3.3-70b-versatile",
    "qwen/qwen3.8-27b",
    "qwen/qwen3-32b",
    "openai/gpt-oss-20b",
    "llama-3.1-8b-instant",
]

NON_CHAT_KEYWORDS = ("whisper", "orpheus", "guard", "safeguard", "tts")


def model_priority(model_id: str) -> tuple:
    mid = model_id.lower()
    if mid in MODEL_RANKING:
        return (0, MODEL_RANKING.index(mid), mid)
    if any(k in mid for k in NON_CHAT_KEYWORDS):
        return (2, 0, mid)
    # Any newly released chat models not yet in MODEL_RANKING appear right after the ranked list
    return (1, 0, mid)


def get_groq_models() -> list[str]:
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise SystemExit(
            "GROQ_API_KEY is not set. Add GROQ_API_KEY=gsk_... to your .env file "
            "or set it in PowerShell before running this script."
        )

    client = Groq(api_key=api_key)
    response = client.models.list()

    # Filter out inactive models if the attribute is present, then sort best -> worst
    active_models = [
        m for m in response.data if getattr(m, "active", True)
    ]
    sorted_models = sorted(active_models, key=lambda m: model_priority(m.id))

    print(f"Available Groq models ({len(sorted_models)} total, ranked best to worst):")
    for rank, model in enumerate(sorted_models, start=1):
        ctx = getattr(model, "context_window", "N/A")
        print(f"{rank}. {model.id}  (owner: {model.owned_by}, context: {ctx})")

    return [m.id for m in sorted_models]


if __name__ == "__main__":
    ranked_ids = get_groq_models()