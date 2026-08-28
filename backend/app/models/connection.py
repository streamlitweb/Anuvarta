from app.extensions import db
from app.models.mixins import TimestampMixin
from app.models.enums import ConnectionRequestStatus


class ConnectionRequest(db.Model, TimestampMixin):
    __tablename__ = "connection_requests"

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(
        db.String(20), nullable=False, default=ConnectionRequestStatus.PENDING
    )
    responded_at = db.Column(db.DateTime, nullable=True)

    sender = db.relationship("User", foreign_keys=[sender_id])
    receiver = db.relationship("User", foreign_keys=[receiver_id])

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "senderId": self.sender_id,
            "receiverId": self.receiver_id,
            "status": self.status,
            "createdAt": self.created_at.isoformat(),
            "respondedAt": self.responded_at.isoformat() if self.responded_at else None,
        }


class Connection(db.Model, TimestampMixin):
    """Created once a ConnectionRequest is accepted. Represents an active,
    chat-eligible relationship between two users."""

    __tablename__ = "connections"

    id = db.Column(db.Integer, primary_key=True)
    user_a_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    user_b_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    connection_request_id = db.Column(
        db.Integer, db.ForeignKey("connection_requests.id"), nullable=False
    )

    user_a = db.relationship("User", foreign_keys=[user_a_id])
    user_b = db.relationship("User", foreign_keys=[user_b_id])

    messages = db.relationship(
        "Message", backref="connection", cascade="all, delete-orphan",
        order_by="Message.created_at",
    )

    __table_args__ = (
        db.UniqueConstraint("user_a_id", "user_b_id", name="uq_connection_pair"),
    )

    def other_user_id(self, current_user_id: int) -> int:
        return self.user_b_id if current_user_id == self.user_a_id else self.user_a_id

    def includes_user(self, user_id: int) -> bool:
        return user_id in (self.user_a_id, self.user_b_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "userAId": self.user_a_id,
            "userBId": self.user_b_id,
            "createdAt": self.created_at.isoformat(),
        }
