"""Deterministic, explainable compatibility scoring.

Given two users A and B, the compatibility score combines three signals:

    A -> B preference match   (weight: MATCH_WEIGHT_A_TO_B)
        How well B's interest/self profile satisfies what A is looking for.
        cosine_similarity(A.preference_vector, B.interest_vector)

    B -> A preference match   (weight: MATCH_WEIGHT_B_TO_A)
        How well A's interest/self profile satisfies what B is looking for.
        cosine_similarity(B.preference_vector, A.interest_vector)

    Shared interest similarity (weight: MATCH_WEIGHT_SHARED_INTERESTS)
        cosine_similarity(A.interest_vector, B.interest_vector)

All three are cosine similarities in [-1, 1] (embeddings are normalized, so
in practice [0, 1]-ish for semantically related text). Each is rescaled to
a 0-100 percentage, combined via the configured weights, and rounded to the
nearest integer. Weights are configurable via environment variables and
must sum to 1.0 (see app/config).

This calculation never involves Groq or any LLM call — it is pure
arithmetic over stored/retrieved vectors and is therefore reproducible.
"""

import math


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def similarity_to_percent(similarity: float) -> int:
    """Maps cosine similarity [-1, 1] to a 0-100 percentage."""
    clamped = max(-1.0, min(1.0, similarity))
    return round(((clamped + 1.0) / 2.0) * 100)


def calculate_compatibility(
    a_preference_vector: list[float],
    a_interest_vector: list[float],
    b_preference_vector: list[float],
    b_interest_vector: list[float],
    weight_a_to_b: float,
    weight_b_to_a: float,
    weight_shared_interests: float,
) -> dict:
    a_to_b = similarity_to_percent(cosine_similarity(a_preference_vector, b_interest_vector))
    b_to_a = similarity_to_percent(cosine_similarity(b_preference_vector, a_interest_vector))
    shared_interests = similarity_to_percent(
        cosine_similarity(a_interest_vector, b_interest_vector)
    )

    total = (
        a_to_b * weight_a_to_b
        + b_to_a * weight_b_to_a
        + shared_interests * weight_shared_interests
    )

    return {
        "compatibilityScore": round(total),
        "preferenceMatch": round((a_to_b + b_to_a) / 2),
        "aToBPreferenceMatch": a_to_b,
        "bToAPreferenceMatch": b_to_a,
        "interestSimilarity": shared_interests,
    }


def common_interests(a_interest_names: list[str], b_interest_names: list[str]) -> list[str]:
    a_lower = {name.lower(): name for name in a_interest_names}
    b_lower_set = {name.lower() for name in b_interest_names}
    return [original for lower, original in a_lower.items() if lower in b_lower_set]
