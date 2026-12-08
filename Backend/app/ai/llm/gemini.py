import os
import asyncio
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

class GeminiProvider:

    def __init__(self):
        api_key=os.getenv("GEMINI_API_KEY")
        self.model=os.getenv("GEMINI_MODEL")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")
        if not self.model:
            raise ValueError("GEMINI_MODEL is missing.")
        self.client = genai.Client(api_key=api_key)

   
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = False
    ) -> str:

        config_kwargs = {
            "system_instruction": system_prompt,
            "temperature": 0.2,
            "max_output_tokens": 4096,
        }

        if json_mode:
            config_kwargs["response_mime_type"] = "application/json"

        config = types.GenerateContentConfig(**config_kwargs)

        max_attempts = 4

        for attempt in range(max_attempts):

            try:
                response = await self.client.aio.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=config
                )

                if not response.text:
                    raise RuntimeError("Gemini returned an empty response.")

                return response.text

            except errors.APIError as exc:

                # Retry only temporary server errors
                retryable_codes = {500, 502, 503, 504}

                if exc.code not in retryable_codes:
                    raise RuntimeError(
                        f"Gemini API error ({exc.code}): {exc.message}"
                    ) from exc

                # No attempts remaining
                if attempt == max_attempts - 1:
                    raise RuntimeError(
                        f"Gemini failed after {max_attempts} attempts: {exc}"
                    ) from exc

                # Exponential backoff: 1, 2, 4 seconds
                delay = 2 ** attempt

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {delay} seconds... "
                    f"(Attempt {attempt + 1}/{max_attempts})"
                )

                await asyncio.sleep(delay)

            except Exception as exc:
                raise RuntimeError(
                    f"Unexpected Gemini error: {exc}"
                ) from exc

    async def close(self):
        await self.client.aio.aclose()
     
