from datetime import datetime, timezone

from flask import current_app

from app.extensions import db
from app.ai.embedding_service import EmbeddingService
from app.repositories.vector_repository import VectorRepository
from app.repositories.profile_repository import get_profile_by_user_id
from app.services.ai_processing_service import get_ai_extraction
from app.models.enums import ProfileStatus
from app.utils.errors import NotFoundError


def _get_embedding_service() -> EmbeddingService:
    return EmbeddingService(current_app.config["EMBEDDING_MODEL"])


def _get_vector_repository() -> VectorRepository:
    return VectorRepository(current_app.config["CHROMA_PERSIST_DIRECTORY"])


def reindex_profile(user_id: int) -> dict:
    """Regenerates embeddings from current profile + AI-extracted data and
    upserts them into ChromaDB. Called after profile updates and AI
    processing so vectors never go stale."""
    profile = get_profile_by_user_id(user_id)
    if not profile:
        raise NotFoundError("Profile not found. Please create your profile first.")

    interest_names = [ui.interest.name for ui in profile.interests]
    extracted = get_ai_extraction(profile)

    embedder = _get_embedding_service()
    interest_text = embedder.build_interest_text(profile.bio, interest_names, extracted)
    preference_text = embedder.build_preference_text(profile.looking_for, extracted)

    interest_vector = embedder.embed_text(interest_text)
    preference_vector = embedder.embed_text(preference_text)

    metadata = {
        "user_id": profile.user_id,
        "gender": profile.gender,
        "preferred_gender": profile.preferred_gender,
        "relationship_intent": profile.relationship_intent,
        "status": profile.status,
    }

    vector_repo = _get_vector_repository()
    vector_repo.upsert_user_vectors(profile.user_id, interest_vector, preference_vector, metadata)

    profile.is_indexed = True
    profile.indexed_at = datetime.now(timezone.utc)
    db.session.commit()

    return {"isIndexed": True, "indexedAt": profile.indexed_at.isoformat()}


def remove_profile_from_index(user_id: int) -> None:
    vector_repo = _get_vector_repository()
    vector_repo.delete_user_vectors(user_id)
