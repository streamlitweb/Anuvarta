from app.matching.eligibility import (
    get_excluded_user_ids,
    is_eligible_candidate,
    mutual_gender_preference_ok,
)
from app.models.connection import Connection, ConnectionRequest
from app.models.enums import (
    ConnectionRequestStatus,
    Gender,
    PreferredGender,
    ProfileStatus,
    RelationshipIntent,
)
from tests.conftest import make_user_with_profile


def test_user_never_matches_self(db):
    user, profile = make_user_with_profile(db, "self@example.com")
    excluded = get_excluded_user_ids(user.id)
    assert not is_eligible_candidate(profile, profile, excluded)


def test_male_preferring_female_excludes_incompatible_gender_candidate(db):
    _, viewer_profile = make_user_with_profile(
        db, "viewer@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.FEMALE
    )
    _, male_candidate = make_user_with_profile(
        db, "male@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.FEMALE
    )
    excluded = get_excluded_user_ids(viewer_profile.user_id)
    assert not is_eligible_candidate(viewer_profile, male_candidate, excluded)


def test_mutual_gender_preference_requires_both_directions(db):
    _, viewer_profile = make_user_with_profile(
        db, "viewer2@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.FEMALE
    )
    # Candidate is female (satisfies viewer) but only wants non-binary (does not satisfy candidate side)
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate2@example.com",
        gender=Gender.FEMALE,
        preferred_gender=PreferredGender.NON_BINARY,
    )
    assert not mutual_gender_preference_ok(viewer_profile, candidate_profile)


def test_preferred_gender_any_matches_all(db):
    _, viewer_profile = make_user_with_profile(
        db, "viewer3@example.com", gender=Gender.FEMALE, preferred_gender=PreferredGender.ANY
    )
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate3@example.com",
        gender=Gender.MALE,
        preferred_gender=PreferredGender.ANY,
    )
    assert mutual_gender_preference_ok(viewer_profile, candidate_profile)


def test_incompatible_relationship_intent_excluded(db):
    _, viewer_profile = make_user_with_profile(
        db,
        "viewer4@example.com",
        gender=Gender.FEMALE,
        preferred_gender=PreferredGender.ANY,
        relationship_intent=RelationshipIntent.FRIENDSHIP,
    )
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate4@example.com",
        gender=Gender.MALE,
        preferred_gender=PreferredGender.ANY,
        relationship_intent=RelationshipIntent.DATING,
    )
    excluded = get_excluded_user_ids(viewer_profile.user_id)
    assert not is_eligible_candidate(viewer_profile, candidate_profile, excluded)


def test_dating_and_life_partner_intents_are_compatible(db):
    _, viewer_profile = make_user_with_profile(
        db,
        "viewer5@example.com",
        gender=Gender.FEMALE,
        preferred_gender=PreferredGender.ANY,
        relationship_intent=RelationshipIntent.DATING,
    )
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate5@example.com",
        gender=Gender.MALE,
        preferred_gender=PreferredGender.ANY,
        relationship_intent=RelationshipIntent.LIFE_PARTNER,
    )
    excluded = get_excluded_user_ids(viewer_profile.user_id)
    assert is_eligible_candidate(viewer_profile, candidate_profile, excluded)


def test_inactive_profile_status_excluded(db):
    _, viewer_profile = make_user_with_profile(
        db, "viewer6@example.com", preferred_gender=PreferredGender.ANY
    )
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate6@example.com",
        gender=Gender.MALE,
        preferred_gender=PreferredGender.ANY,
        status=ProfileStatus.INCOMPLETE,
    )
    excluded = get_excluded_user_ids(viewer_profile.user_id)
    assert not is_eligible_candidate(viewer_profile, candidate_profile, excluded)


def test_deactivated_user_account_excluded(db):
    _, viewer_profile = make_user_with_profile(
        db, "viewer7@example.com", preferred_gender=PreferredGender.ANY
    )
    _, candidate_profile = make_user_with_profile(
        db,
        "candidate7@example.com",
        gender=Gender.MALE,
        preferred_gender=PreferredGender.ANY,
        is_active=False,
    )
    excluded = get_excluded_user_ids(viewer_profile.user_id)
    assert not is_eligible_candidate(viewer_profile, candidate_profile, excluded)


def test_already_connected_user_excluded_from_recommendations(db):
    user_a, profile_a = make_user_with_profile(
        db, "a@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, profile_b = make_user_with_profile(
        db, "b@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    req = ConnectionRequest(
        sender_id=user_a.id, receiver_id=user_b.id, status=ConnectionRequestStatus.ACCEPTED
    )
    db.session.add(req)
    db.session.flush()
    db.session.add(
        Connection(user_a_id=user_a.id, user_b_id=user_b.id, connection_request_id=req.id)
    )
    db.session.commit()

    excluded = get_excluded_user_ids(user_a.id)
    assert user_b.id in excluded
    assert not is_eligible_candidate(profile_a, profile_b, excluded)


def test_pending_request_excludes_candidate_from_new_recommendations(db):
    user_a, profile_a = make_user_with_profile(
        db, "a2@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, profile_b = make_user_with_profile(
        db, "b2@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    db.session.add(
        ConnectionRequest(
            sender_id=user_a.id, receiver_id=user_b.id, status=ConnectionRequestStatus.PENDING
        )
    )
    db.session.commit()

    excluded = get_excluded_user_ids(user_a.id)
    assert user_b.id in excluded


def test_declined_request_excludes_candidate_from_resurfacing(db):
    user_a, profile_a = make_user_with_profile(
        db, "a3@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, profile_b = make_user_with_profile(
        db, "b3@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    db.session.add(
        ConnectionRequest(
            sender_id=user_b.id, receiver_id=user_a.id, status=ConnectionRequestStatus.DECLINED
        )
    )
    db.session.commit()

    excluded = get_excluded_user_ids(user_a.id)
    assert user_b.id in excluded


def test_cancelled_request_does_not_exclude_candidate(db):
    user_a, profile_a = make_user_with_profile(
        db, "a4@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, profile_b = make_user_with_profile(
        db, "b4@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    db.session.add(
        ConnectionRequest(
            sender_id=user_a.id, receiver_id=user_b.id, status=ConnectionRequestStatus.CANCELLED
        )
    )
    db.session.commit()

    excluded = get_excluded_user_ids(user_a.id)
    assert user_b.id not in excluded
