"""Matching pipeline orchestration.

    user requests matches
            |
            v
    apply hard eligibility filters          (app.matching.eligibility)
            |
            v
    retrieve semantically relevant candidates (ChromaDB, via VectorRepository)
            |
            v
    evaluate mutual preference compatibility  (app.matching.scoring)
            |
            v
    calculate deterministic compatibility score
            |
            v
    rank candidates, return top N

Groq is not involved in this pipeline. It only ever contributes the
structured text that feeds embedding generation upstream (see
app.services.ai_processing_service / app.services.indexing_service).
"""

import logging

from flask import current_app

from app.ai.embedding_service import EmbeddingService
from app.matching.eligibility import get_excluded_user_ids, is_eligible_candidate
from app.matching.scoring import calculate_compatibility, common_interests
from app.models.enums import ProfileStatus
from app.models.profile import Profile
from app.models.user import User
from app.repositories.profile_repository import get_profile_by_user_id
from app.repositories.vector_repository import VectorRepository
from app.utils.errors import NotFoundError

logger = logging.getLogger(__name__)


def _get_vector_repository() -> VectorRepository:
    return VectorRepository(current_app.config["CHROMA_PERSIST_DIRECTORY"])


def _get_embedding_service() -> EmbeddingService:
    return EmbeddingService(current_app.config["EMBEDDING_MODEL"])


def get_top_matches(user_id: int) -> list[dict]:
    user_profile = get_profile_by_user_id(user_id)
    if not user_profile:
        raise NotFoundError("Profile not found. Please create your profile first.")
    if user_profile.status != ProfileStatus.ACTIVE:
        raise NotFoundError(
            "Complete and process your profile (AI processing + indexing) before requesting matches."
        )
    if not user_profile.is_indexed:
        raise NotFoundError(
            "Your profile is not indexed yet. Save your profile to generate embeddings first."
        )

    vector_repo = _get_vector_repository()

    a_preference_vector = vector_repo.get_preference_vector(user_id)
    a_interest_vector = vector_repo.get_interest_vector(user_id)
    if a_preference_vector is None or a_interest_vector is None:
        raise NotFoundError("Your profile vectors are missing. Please re-index your profile.")

    excluded_user_ids = get_excluded_user_ids(user_id)

    # Retrieve a broad semantic candidate pool first (retrieval), then apply
    # hard eligibility filters against real profile/business data (not
    # trusted from vector metadata alone) before any scoring happens.
    pool_size = current_app.config["CANDIDATE_POOL_SIZE"]
    raw_candidates = vector_repo.query_similar_interests(
        preference_vector=a_preference_vector, n_results=pool_size
    )

    weight_a_to_b = current_app.config["MATCH_WEIGHT_A_TO_B"]
    weight_b_to_a = current_app.config["MATCH_WEIGHT_B_TO_A"]
    weight_shared = current_app.config["MATCH_WEIGHT_SHARED_INTERESTS"]

    a_interest_names = [ui.interest.name for ui in user_profile.interests]

    scored = []
    for candidate in raw_candidates:
        candidate_user_id = candidate["user_id"]
        candidate_profile = get_profile_by_user_id(candidate_user_id)
        if not candidate_profile:
            continue
        if not is_eligible_candidate(user_profile, candidate_profile, excluded_user_ids):
            continue

        b_interest_vector = vector_repo.get_interest_vector(candidate_user_id)
        b_preference_vector = vector_repo.get_preference_vector(candidate_user_id)
        if b_interest_vector is None or b_preference_vector is None:
            continue

        result = calculate_compatibility(
            a_preference_vector=a_preference_vector,
            a_interest_vector=a_interest_vector,
            b_preference_vector=b_preference_vector,
            b_interest_vector=b_interest_vector,
            weight_a_to_b=weight_a_to_b,
            weight_b_to_a=weight_b_to_a,
            weight_shared_interests=weight_shared,
        )

        b_interest_names = [ui.interest.name for ui in candidate_profile.interests]
        shared = common_interests(a_interest_names, b_interest_names)

        candidate_user = User.query.get(candidate_user_id)

        scored.append(
            {
                "userId": candidate_user_id,
                "name": candidate_profile.name,
                "age": candidate_profile.age(),
                "photoUrl": candidate_user.photo_url() if candidate_user else None,
                "bio": candidate_profile.bio,
                "relationshipIntent": candidate_profile.relationship_intent,
                "locationCity": candidate_profile.location_city,
                "locationCountry": candidate_profile.location_country,
                "compatibilityScore": result["compatibilityScore"],
                "interestSimilarity": result["interestSimilarity"],
                "preferenceMatch": result["preferenceMatch"],
                "commonInterests": shared,
                "reasons": _build_reasons(result, shared, user_profile, candidate_profile),
            }
        )

    scored.sort(key=lambda m: m["compatibilityScore"], reverse=True)
    top_n = current_app.config["TOP_MATCHES_COUNT"]
    return scored[:top_n]


def _build_reasons(result: dict, shared: list[str], user_profile: Profile, candidate_profile: Profile) -> list[str]:
    reasons = []
    if result["preferenceMatch"] >= 70:
        reasons.append("Strong mutual preference alignment")
    if shared:
        reasons.append(f"{len(shared)} shared interest{'s' if len(shared) != 1 else ''}")
    if user_profile.relationship_intent == candidate_profile.relationship_intent:
        reasons.append("Same relationship intent")
    else:
        reasons.append("Compatible relationship intent")
    if not reasons:
        reasons.append("Semantically compatible profile")
    return reasons
