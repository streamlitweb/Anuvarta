import pytest

from app.models.enums import Gender, PreferredGender
from app.services.chat_service import list_messages, send_message
from app.services.connection_service import accept_connection_request, send_connection_request
from app.utils.errors import ForbiddenError, ValidationError
from tests.conftest import make_user_with_profile


def _two_users(db, suffix):
    user_a, _ = make_user_with_profile(
        db, f"ca{suffix}@example.com", preferred_gender=PreferredGender.ANY
    )
    user_b, _ = make_user_with_profile(
        db, f"cb{suffix}@example.com", gender=Gender.MALE, preferred_gender=PreferredGender.ANY
    )
    return user_a, user_b


def _connected_pair(db, suffix):
    user_a, user_b = _two_users(db, suffix)
    req = send_connection_request(user_a.id, user_b.id)
    connection = accept_connection_request(user_b.id, req.id)
    return user_a, user_b, connection


def test_connected_users_can_send_and_read_messages(db):
    user_a, user_b, connection = _connected_pair(db, 1)

    send_message(user_a.id, connection.id, "hello there")
    messages = list_messages(user_b.id, connection.id)

    assert len(messages) == 1
    assert messages[0].content == "hello there"
    assert messages[0].sender_id == user_a.id


def test_unrelated_user_cannot_read_messages(db):
    user_a, user_b, connection = _connected_pair(db, 2)
    outsider, _ = make_user_with_profile(db, "outsider2@example.com")

    with pytest.raises(ForbiddenError):
        list_messages(outsider.id, connection.id)


def test_unrelated_user_cannot_send_messages(db):
    user_a, user_b, connection = _connected_pair(db, 3)
    outsider, _ = make_user_with_profile(db, "outsider3@example.com")

    with pytest.raises(ForbiddenError):
        send_message(outsider.id, connection.id, "hi")


def test_empty_message_rejected(db):
    user_a, user_b, connection = _connected_pair(db, 4)

    with pytest.raises(ValidationError):
        send_message(user_a.id, connection.id, "   ")


def test_reading_marks_other_users_messages_as_read(db):
    user_a, user_b, connection = _connected_pair(db, 5)
    send_message(user_a.id, connection.id, "hey")

    messages = list_messages(user_b.id, connection.id)

    assert messages[0].is_read is True
