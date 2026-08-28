"""JSON-schema-like validation for Groq's structured profile extraction output.

We do not use a full JSON-schema library here — the shape is simple enough
that explicit field-by-field validation is clearer and avoids trusting
malformed/partial AI output.
"""

from app.utils.errors import AIServiceError

EXPECTED_LIST_FIELDS = [
    "interests",
    "personality_traits",
    "values",
    "lifestyle",
    "desired_partner_traits",
    "desired_partner_interests",
    "desired_partner_lifestyle",
]

MAX_ITEMS_PER_FIELD = 15
MAX_ITEM_LENGTH = 60


def validate_extraction_result(data: dict) -> dict:
    if not isinstance(data, dict):
        raise AIServiceError("AI extraction response was not a JSON object.")

    cleaned = {}
    for field in EXPECTED_LIST_FIELDS:
        raw_value = data.get(field, [])
        if raw_value is None:
            raw_value = []
        if not isinstance(raw_value, list):
            raise AIServiceError(f"AI extraction field '{field}' was not a list.")

        items = []
        for item in raw_value[:MAX_ITEMS_PER_FIELD]:
            if not isinstance(item, (str, int, float)):
                continue
            text = str(item).strip()
            if text and len(text) <= MAX_ITEM_LENGTH:
                items.append(text)
        cleaned[field] = items

    return cleaned
