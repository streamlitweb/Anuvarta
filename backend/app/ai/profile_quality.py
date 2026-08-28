"""Basic profile-quality heuristics. This assists the trust/quality signal
described in app/services/trust_service.py — it is NOT identity verification.
"""

MIN_QUALITY_BIO_LENGTH = 40


def looks_like_low_effort_bio(bio: str) -> bool:
    if not bio or len(bio.strip()) < MIN_QUALITY_BIO_LENGTH:
        return True
    words = bio.lower().split()
    if not words:
        return True
    # Highly repetitive text is a simple, explainable spam signal.
    unique_ratio = len(set(words)) / len(words)
    return unique_ratio < 0.4
