from datetime import datetime, timezone

from app.extensions import db
from app.models.connection import Connection, ConnectionRequest
from app.models.enums import ConnectionRequestStatus
from app.repositories.profile_repository import get_profile_by_user_id
from app.utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError


def send_connection_request(sender_id: int, receiver_id) -> ConnectionRequest:
    if not isinstance(receiver_id, int):
        raise ValidationError("receiverId is required and must be a user id.")
    if receiver_id == sender_id:
        raise ValidationError("You cannot send a connection request to yourself.")

    if not get_profile_by_user_id(receiver_id):
        raise NotFoundError("Recipient profile not found.")

    existing_connection = Connection.query.filter(
        db.or_(
            db.and_(Connection.user_a_id == sender_id, Connection.user_b_id == receiver_id),
            db.and_(Connection.user_a_id == receiver_id, Connection.user_b_id == sender_id),
        )
    ).first()
    if existing_connection:
        raise ConflictError("You are already connected with this user.")

    existing_active_request = ConnectionRequest.query.filter(
        db.or_(
            db.and_(
                ConnectionRequest.sender_id == sender_id,
                ConnectionRequest.receiver_id == receiver_id,
            ),
            db.and_(
                ConnectionRequest.sender_id == receiver_id,
                ConnectionRequest.receiver_id == sender_id,
            ),
        ),
        ConnectionRequest.status == ConnectionRequestStatus.PENDING,
    ).first()
    if existing_active_request:
        raise ConflictError("A connection request is already pending between you and this user.")

    connection_request = ConnectionRequest(
        sender_id=sender_id, receiver_id=receiver_id, status=ConnectionRequestStatus.PENDING
    )
    db.session.add(connection_request)
    db.session.commit()
    return connection_request


def _get_request_or_404(request_id: int) -> ConnectionRequest:
    connection_request = ConnectionRequest.query.get(request_id)
    if not connection_request:
        raise NotFoundError("Connection request not found.")
    return connection_request


def accept_connection_request(user_id: int, request_id: int) -> Connection:
    connection_request = _get_request_or_404(request_id)
    if connection_request.receiver_id != user_id:
        raise ForbiddenError("Only the recipient can accept this connection request.")
    if connection_request.status != ConnectionRequestStatus.PENDING:
        raise ConflictError(
            f"This request is {connection_request.status} and can no longer be accepted."
        )

    connection_request.status = ConnectionRequestStatus.ACCEPTED
    connection_request.responded_at = datetime.now(timezone.utc)

    connection = Connection(
        user_a_id=connection_request.sender_id,
        user_b_id=connection_request.receiver_id,
        connection_request_id=connection_request.id,
    )
    db.session.add(connection)
    db.session.commit()
    return connection


def decline_connection_request(user_id: int, request_id: int) -> ConnectionRequest:
    connection_request = _get_request_or_404(request_id)
    if connection_request.receiver_id != user_id:
        raise ForbiddenError("Only the recipient can decline this connection request.")
    if connection_request.status != ConnectionRequestStatus.PENDING:
        raise ConflictError(
            f"This request is {connection_request.status} and can no longer be declined."
        )

    connection_request.status = ConnectionRequestStatus.DECLINED
    connection_request.responded_at = datetime.now(timezone.utc)
    db.session.commit()
    return connection_request


def cancel_connection_request(user_id: int, request_id: int) -> ConnectionRequest:
    connection_request = _get_request_or_404(request_id)
    if connection_request.sender_id != user_id:
        raise ForbiddenError("Only the sender can cancel this connection request.")
    if connection_request.status != ConnectionRequestStatus.PENDING:
        raise ConflictError(
            f"This request is {connection_request.status} and can no longer be cancelled."
        )

    connection_request.status = ConnectionRequestStatus.CANCELLED
    connection_request.responded_at = datetime.now(timezone.utc)
    db.session.commit()
    return connection_request


def list_incoming_requests(user_id: int) -> list[ConnectionRequest]:
    return (
        ConnectionRequest.query.filter_by(
            receiver_id=user_id, status=ConnectionRequestStatus.PENDING
        )
        .order_by(ConnectionRequest.created_at.desc())
        .all()
    )


def list_outgoing_requests(user_id: int) -> list[ConnectionRequest]:
    return (
        ConnectionRequest.query.filter_by(
            sender_id=user_id, status=ConnectionRequestStatus.PENDING
        )
        .order_by(ConnectionRequest.created_at.desc())
        .all()
    )


def list_connections(user_id: int) -> list[Connection]:
    return (
        Connection.query.filter(
            db.or_(Connection.user_a_id == user_id, Connection.user_b_id == user_id)
        )
        .order_by(Connection.created_at.desc())
        .all()
    )
