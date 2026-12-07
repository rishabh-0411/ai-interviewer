
from google import genai
from google.genai import types
from google.genai import errors

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings


class GeminiProvider:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    @retry(
        retry=retry_if_exception_type(errors.ServerError),
        wait=wait_exponential(multiplier=1, min=2, max=4),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def generate_text(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=4096,
            ),
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text

    @retry(
        retry=retry_if_exception_type(errors.ServerError),
        wait=wait_exponential(multiplier=1, min=2, max=4),
        stop=stop_after_attempt(3),
        reraise=True,
    )
    def generate_json(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=4096,
                response_mime_type="application/json",
            ),
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text
