import json
import logging
from datetime import datetime, timezone

from flask import current_app

from app.extensions import db
from app.ai.groq_client import GroqProfileExtractor
from app.repositories.profile_repository import get_profile_by_user_id
from app.utils.errors import AIServiceError, NotFoundError

logger = logging.getLogger(__name__)


def _get_extractor() -> GroqProfileExtractor:
    return GroqProfileExtractor(
        api_key=current_app.config["GROQ_API_KEY"],
        model=current_app.config["GROQ_MODEL"],
    )


def process_profile_with_ai(user_id: int) -> dict:
    """Sends the user's profile text to Groq for structured extraction.

    On failure, the profile's existing data is left untouched; only the
    failure flag is set so the caller can retry later.
    """
    profile = get_profile_by_user_id(user_id)
    if not profile:
        raise NotFoundError("Profile not found. Please create your profile first.")

    interest_names = [ui.interest.name for ui in profile.interests]

    try:
        extractor = _get_extractor()
        result = extractor.extract(
            bio=profile.bio, interests=interest_names, looking_for=profile.looking_for
        )
    except AIServiceError as exc:
        logger.warning("AI processing failed for user_id=%s: %s", user_id, exc)
        profile.ai_processing_failed = True
        db.session.commit()
        raise

    profile.ai_extracted_json = json.dumps(result)
    profile.ai_processed_at = datetime.now(timezone.utc)
    profile.ai_processing_failed = False
    # Structured extraction changed -> embeddings/ChromaDB are now stale.
    profile.is_indexed = False
    db.session.commit()

    return result


def get_ai_extraction(profile) -> dict | None:
    if not profile.ai_extracted_json:
        return None
    try:
        return json.loads(profile.ai_extracted_json)
    except json.JSONDecodeError:
        return None
