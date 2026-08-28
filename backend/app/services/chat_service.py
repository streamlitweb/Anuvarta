from app.extensions import db
from app.models.connection import Connection
from app.models.message import Message
from app.utils.errors import ForbiddenError, NotFoundError
from app.utils.validation import validate_message_content


def get_connection_or_404(connection_id: int) -> Connection:
    connection = Connection.query.get(connection_id)
    if not connection:
        raise NotFoundError("Connection not found.")
    return connection


def _authorize(user_id: int, connection: Connection) -> None:
    if not connection.includes_user(user_id):
        raise ForbiddenError("You are not part of this connection.")


def list_messages(user_id: int, connection_id: int) -> list[Message]:
    connection = get_connection_or_404(connection_id)
    _authorize(user_id, connection)

    Message.query.filter(
        Message.connection_id == connection_id,
        Message.sender_id != user_id,
        Message.is_read.is_(False),
    ).update({"is_read": True})
    db.session.commit()

    return (
        Message.query.filter_by(connection_id=connection_id)
        .order_by(Message.created_at.asc())
        .all()
    )


def send_message(user_id: int, connection_id: int, content: str) -> Message:
    connection = get_connection_or_404(connection_id)
    _authorize(user_id, connection)
    validate_message_content(content)

    message = Message(connection_id=connection_id, sender_id=user_id, content=content.strip())
    db.session.add(message)
    db.session.commit()
    return message
