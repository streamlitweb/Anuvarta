import json
import logging

from groq import Groq

from app.ai.schemas import validate_extraction_result
from app.utils.errors import AIServiceError

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM_PROMPT = """You are a profile-understanding assistant for a matchmaking \
application. Given a user's bio, interests list, and a description of who they are looking \
for, extract structured semantic information.

Respond with ONLY a JSON object with these exact keys (all values are arrays of short strings):
- interests: concrete interests/hobbies mentioned or implied
- personality_traits: personality descriptors (e.g. "curious", "adventurous")
- values: values or priorities implied by the text (e.g. "honesty", "growth")
- lifestyle: lifestyle characteristics (e.g. "active", "night owl", "homebody")
- desired_partner_traits: personality traits they want in a partner
- desired_partner_interests: interests/hobbies they want a partner to share
- desired_partner_lifestyle: lifestyle characteristics they want in a partner

Do not include any explanation, markdown, or text outside the JSON object."""


class GroqProfileExtractor:
    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self._model = model
        self._client = Groq(api_key=api_key) if api_key else None

    def extract(self, bio: str, interests: list[str], looking_for: str) -> dict:
        if not self._client:
            raise AIServiceError("Groq API key is not configured.")

        user_content = (
            f"Bio: {bio}\n"
            f"Interests: {', '.join(interests)}\n"
            f"Looking for: {looking_for}"
        )

        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": user_content},
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            raw_text = response.choices[0].message.content
        except Exception as exc:
            logger.error("Groq API call failed: %s", exc)
            raise AIServiceError(f"Groq API request failed: {exc}")

        try:
            parsed = json.loads(raw_text)
        except (json.JSONDecodeError, TypeError) as exc:
            logger.error("Groq returned malformed JSON: %s", raw_text)
            raise AIServiceError(f"Groq returned malformed JSON: {exc}")

        return validate_extraction_result(parsed)
