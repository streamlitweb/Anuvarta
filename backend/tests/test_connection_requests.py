import pytest

from app.models.connection import Connection, ConnectionRequest
from app.models.enums import ConnectionRequestStatus, PreferredGender, Gender
from app.services.connection_service import send_connection_request
from app.utils.errors import ConflictError, ValidationError
from tests.conftest import make_user_with_profile


def test_send_connection_request_creates_pending_request(db):
    user_a, _ = make_user_with_profile(db, "a@example.com", preferred_gender=PreferredGender.ANY)
    user_b, _ = make_user_with_profile(
        db, "b@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    req = send_connection_request(user_a.id, user_b.id)
    assert req.status == ConnectionRequestStatus.PENDING
    assert req.sender_id == user_a.id
    assert req.receiver_id == user_b.id


def test_cannot_send_connection_request_to_self(db):
    user_a, _ = make_user_with_profile(db, "a2@example.com", preferred_gender=PreferredGender.ANY)
    with pytest.raises(ValidationError):
        send_connection_request(user_a.id, user_a.id)


def test_duplicate_pending_request_rejected(db):
    user_a, _ = make_user_with_profile(db, "a3@example.com", preferred_gender=PreferredGender.ANY)
    user_b, _ = make_user_with_profile(
        db, "b3@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    send_connection_request(user_a.id, user_b.id)
    with pytest.raises(ConflictError):
        send_connection_request(user_a.id, user_b.id)


def test_duplicate_request_rejected_in_reverse_direction(db):
    user_a, _ = make_user_with_profile(db, "a4@example.com", preferred_gender=PreferredGender.ANY)
    user_b, _ = make_user_with_profile(
        db, "b4@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    send_connection_request(user_a.id, user_b.id)
    with pytest.raises(ConflictError):
        send_connection_request(user_b.id, user_a.id)


def test_cannot_request_connection_with_already_connected_user(db):
    user_a, _ = make_user_with_profile(db, "a5@example.com", preferred_gender=PreferredGender.ANY)
    user_b, _ = make_user_with_profile(
        db, "b5@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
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

    with pytest.raises(ConflictError):
        send_connection_request(user_a.id, user_b.id)


def test_connections_endpoint_requires_authentication(client):
    resp = client.post("/api/connections", json={"receiverId": 1})
    assert resp.status_code == 401
