import json

import bcrypt
from app.extensions import db
from app.models.mixins import TimestampMixin, utcnow


class User(db.Model, TimestampMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    email_verified = db.Column(db.Boolean, default=False, nullable=False)

    # Face verification (login security gate). Deliberately separate from
    # ProfileTrust, which is documented as NOT identity verification.
    photo_filename = db.Column(db.String(255), nullable=True)
    photo_public_id = db.Column(db.String(255), nullable=True)
    face_embedding_json = db.Column(db.Text, nullable=True)
    face_registered_at = db.Column(db.DateTime, nullable=True)

    profile = db.relationship(
        "Profile", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    trust = db.relationship(
        "ProfileTrust", backref="user", uselist=False, cascade="all, delete-orphan"
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = bcrypt.hashpw(
            raw_password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    def check_password(self, raw_password: str) -> bool:
        return bcrypt.checkpw(
            raw_password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def has_face_enrolled(self) -> bool:
        return self.face_embedding_json is not None

    def get_face_embedding(self) -> list[float] | None:
        if self.face_embedding_json is None:
            return None
        return json.loads(self.face_embedding_json)

    def set_face_embedding(self, vector: list[float]) -> None:
        self.face_embedding_json = json.dumps(vector)
        self.face_registered_at = utcnow()

    def photo_url(self) -> str | None:
        return self.photo_filename

    def to_public_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "isActive": self.is_active,
            "emailVerified": self.email_verified,
            "createdAt": self.created_at.isoformat(),
            "photoUrl": self.photo_url(),
            "faceEnrolled": self.has_face_enrolled(),
        }
