import pytest

from app.models.connection import Connection
from app.models.enums import ConnectionRequestStatus, Gender, PreferredGender
from app.services.connection_service import (
    accept_connection_request,
    cancel_connection_request,
    decline_connection_request,
    list_connections,
    send_connection_request,
)
from app.utils.errors import ConflictError, ForbiddenError
from tests.conftest import make_user_with_profile


def _two_users(db, suffix):
    user_a, _ = make_user_with_profile(
        db, f"a{suffix}@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, _ = make_user_with_profile(
        db, f"b{suffix}@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    return user_a, user_b


def test_receiver_can_accept_pending_request(db):
    user_a, user_b = _two_users(db, 1)
    req = send_connection_request(user_a.id, user_b.id)

    connection = accept_connection_request(user_b.id, req.id)

    assert req.status == ConnectionRequestStatus.ACCEPTED
    assert connection.includes_user(user_a.id)
    assert connection.includes_user(user_b.id)


def test_sender_cannot_accept_own_request(db):
    user_a, user_b = _two_users(db, 2)
    req = send_connection_request(user_a.id, user_b.id)

    with pytest.raises(ForbiddenError):
        accept_connection_request(user_a.id, req.id)


def test_receiver_can_decline_pending_request(db):
    user_a, user_b = _two_users(db, 3)
    req = send_connection_request(user_a.id, user_b.id)

    decline_connection_request(user_b.id, req.id)

    assert req.status == ConnectionRequestStatus.DECLINED
    assert list_connections(user_a.id) == []


def test_declined_request_creates_no_connection(db):
    user_a, user_b = _two_users(db, 4)
    req = send_connection_request(user_a.id, user_b.id)
    decline_connection_request(user_b.id, req.id)

    assert Connection.query.count() == 0


def test_cannot_accept_already_declined_request(db):
    user_a, user_b = _two_users(db, 5)
    req = send_connection_request(user_a.id, user_b.id)
    decline_connection_request(user_b.id, req.id)

    with pytest.raises(ConflictError):
        accept_connection_request(user_b.id, req.id)


def test_sender_can_cancel_pending_request(db):
    user_a, user_b = _two_users(db, 6)
    req = send_connection_request(user_a.id, user_b.id)

    cancel_connection_request(user_a.id, req.id)

    assert req.status == ConnectionRequestStatus.CANCELLED


def test_receiver_cannot_cancel_request(db):
    user_a, user_b = _two_users(db, 7)
    req = send_connection_request(user_a.id, user_b.id)

    with pytest.raises(ForbiddenError):
        cancel_connection_request(user_b.id, req.id)


def test_cannot_decline_already_accepted_request(db):
    user_a, user_b = _two_users(db, 8)
    req = send_connection_request(user_a.id, user_b.id)
    accept_connection_request(user_b.id, req.id)

    with pytest.raises(ConflictError):
        decline_connection_request(user_b.id, req.id)


def test_accepted_connection_appears_for_both_users(db):
    user_a, user_b = _two_users(db, 9)
    req = send_connection_request(user_a.id, user_b.id)
    accept_connection_request(user_b.id, req.id)

    assert len(list_connections(user_a.id)) == 1
    assert len(list_connections(user_b.id)) == 1
