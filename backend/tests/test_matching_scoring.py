from app.matching.scoring import (
    calculate_compatibility,
    common_interests,
    cosine_similarity,
    similarity_to_percent,
)

WEIGHTS = dict(weight_a_to_b=0.45, weight_b_to_a=0.45, weight_shared_interests=0.10)


def test_cosine_similarity_identical_vectors_is_one():
    v = [1.0, 0.0, 0.0]
    assert cosine_similarity(v, v) == 1.0


def test_cosine_similarity_orthogonal_vectors_is_zero():
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == 0.0


def test_cosine_similarity_handles_zero_vector():
    assert cosine_similarity([0.0, 0.0], [1.0, 0.0]) == 0.0


def test_similarity_to_percent_bounds():
    assert similarity_to_percent(1.0) == 100
    assert similarity_to_percent(-1.0) == 0
    assert similarity_to_percent(0.0) == 50


def test_compatibility_score_is_deterministic():
    a_pref, a_interest = [1.0, 0.0], [0.5, 0.5]
    b_pref, b_interest = [0.5, 0.5], [1.0, 0.0]

    result_1 = calculate_compatibility(a_pref, a_interest, b_pref, b_interest, **WEIGHTS)
    result_2 = calculate_compatibility(a_pref, a_interest, b_pref, b_interest, **WEIGHTS)

    assert result_1 == result_2


def test_compatibility_score_perfect_alignment_is_high():
    # A's preference vector exactly matches B's interest vector and vice versa.
    a_pref, b_interest = [1.0, 0.0], [1.0, 0.0]
    b_pref, a_interest = [0.0, 1.0], [0.0, 1.0]

    result = calculate_compatibility(a_pref, a_interest, b_pref, b_interest, **WEIGHTS)
    assert result["compatibilityScore"] >= 90


def test_compatibility_score_weights_sum_reflected_in_total():
    a_pref, a_interest = [1.0, 0.0], [1.0, 0.0]
    b_pref, b_interest = [1.0, 0.0], [1.0, 0.0]

    result = calculate_compatibility(a_pref, a_interest, b_pref, b_interest, **WEIGHTS)
    # All three signals are perfect matches -> total should be 100 regardless of weighting.
    assert result["compatibilityScore"] == 100


def test_common_interests_case_insensitive_and_deduped():
    a = ["Hiking", "Travel", "Music"]
    b = ["hiking", "TRAVEL", "Cooking"]
    shared = common_interests(a, b)
    assert set(x.lower() for x in shared) == {"hiking", "travel"}


def test_common_interests_empty_when_no_overlap():
    assert common_interests(["Chess"], ["Football"]) == []
