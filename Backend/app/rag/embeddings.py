import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")
        _client = genai.Client(api_key=api_key)
    return _client


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    client = _get_client()
    vectors: list[list[float]] = []
    batch_size = 50
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        for attempt in range(5):
            try:
                response = client.models.embed_content(
                    model=EMBEDDING_MODEL,
                    contents=batch,
                )
                vectors.extend(list(emb.values) for emb in response.embeddings)
                break
            except errors.APIError as exc:
                if exc.code == 429 and attempt < 4:
                    wait = 20 * (attempt + 1)
                    print(f"Embedding rate limit hit (429). Waiting {wait}s before retrying...")
                    time.sleep(wait)
                else:
                    raise
    return vectors
