"""Deterministic hard eligibility filters.

These are business rules, not AI decisions. A candidate must pass every
filter here before semantic similarity or scoring is ever considered — no
amount of embedding similarity can override them.
"""

from app.extensions import db
from app.models.connection import ConnectionRequest, Connection
from app.models.enums import ConnectionRequestStatus, PreferredGender, ProfileStatus, RelationshipIntent


def gender_preference_matches(viewer_preferred_gender: str, candidate_gender: str) -> bool:
    if viewer_preferred_gender == PreferredGender.ANY:
        return True
    return viewer_preferred_gender == candidate_gender


def mutual_gender_preference_ok(user_profile, candidate_profile) -> bool:
    """Both directions must be satisfied: the viewer must want the
    candidate's gender, AND the candidate must want the viewer's gender."""
    return gender_preference_matches(
        user_profile.preferred_gender, candidate_profile.gender
    ) and gender_preference_matches(
        candidate_profile.preferred_gender, user_profile.gender
    )


def get_excluded_user_ids(user_id: int) -> set[int]:
    """User ids that must never be recommended to `user_id`: anyone with an
    existing accepted connection, a pending request in either direction, or
    a declined request in either direction (treated as a soft block — a
    declined request should not keep resurfacing as a new recommendation).
    """
    excluded: set[int] = set()

    connections = Connection.query.filter(
        db.or_(Connection.user_a_id == user_id, Connection.user_b_id == user_id)
    ).all()
    for conn in connections:
        excluded.add(conn.other_user_id(user_id))

    requests = ConnectionRequest.query.filter(
        db.or_(
            ConnectionRequest.sender_id == user_id,
            ConnectionRequest.receiver_id == user_id,
        ),
        ConnectionRequest.status.in_(
            [ConnectionRequestStatus.PENDING, ConnectionRequestStatus.DECLINED]
        ),
    ).all()
    for req in requests:
        other = req.receiver_id if req.sender_id == user_id else req.sender_id
        excluded.add(other)

    return excluded


def is_eligible_candidate(user_profile, candidate_profile, excluded_user_ids: set[int]) -> bool:
    if candidate_profile.user_id == user_profile.user_id:
        return False
    if candidate_profile.user_id in excluded_user_ids:
        return False
    if candidate_profile.status != ProfileStatus.ACTIVE:
        return False
    if not candidate_profile.user.is_active:
        return False
    if not mutual_gender_preference_ok(user_profile, candidate_profile):
        return False
    if not RelationshipIntent.is_compatible(
        user_profile.relationship_intent, candidate_profile.relationship_intent
    ):
        return False
    return True
