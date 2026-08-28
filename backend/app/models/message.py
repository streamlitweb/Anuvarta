from app.extensions import db
from app.models.mixins import TimestampMixin


class Message(db.Model, TimestampMixin):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    connection_id = db.Column(db.Integer, db.ForeignKey("connections.id"), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)

    sender = db.relationship("User")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "connectionId": self.connection_id,
            "senderId": self.sender_id,
            "content": self.content,
            "isRead": self.is_read,
            "createdAt": self.created_at.isoformat(),
        }
