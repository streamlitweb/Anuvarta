from app.extensions import db
from app.models.mixins import TimestampMixin
from app.models.enums import ProfileStatus


class Profile(db.Model, TimestampMixin):
    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    name = db.Column(db.String(120), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    preferred_gender = db.Column(db.String(20), nullable=False)
    relationship_intent = db.Column(db.String(40), nullable=False)

    bio = db.Column(db.Text, nullable=False, default="")
    looking_for = db.Column(db.Text, nullable=False, default="")

    location_city = db.Column(db.String(120), nullable=True)
    location_country = db.Column(db.String(120), nullable=True)

    status = db.Column(db.String(20), nullable=False, default=ProfileStatus.INCOMPLETE)

    # Structured output from Groq (interests, traits, values, lifestyle, desired-partner info).
    # Stored as JSON text; re-populated on every AI processing run.
    ai_extracted_json = db.Column(db.Text, nullable=True)
    ai_processed_at = db.Column(db.DateTime, nullable=True)
    ai_processing_failed = db.Column(db.Boolean, default=False, nullable=False)

    # Tracks whether embeddings/ChromaDB are in sync with current profile text.
    is_indexed = db.Column(db.Boolean, default=False, nullable=False)
    indexed_at = db.Column(db.DateTime, nullable=True)

    interests = db.relationship(
        "UserInterest", backref="profile", cascade="all, delete-orphan"
    )

    def age(self) -> int:
        from datetime import date

        today = date.today()
        dob = self.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def to_dict(self, include_ai=False) -> dict:
        data = {
            "id": self.id,
            "userId": self.user_id,
            "name": self.name,
            "dateOfBirth": self.date_of_birth.isoformat(),
            "age": self.age(),
            "gender": self.gender,
            "preferredGender": self.preferred_gender,
            "relationshipIntent": self.relationship_intent,
            "bio": self.bio,
            "lookingFor": self.looking_for,
            "locationCity": self.location_city,
            "locationCountry": self.location_country,
            "status": self.status,
            "interests": [ui.interest.name for ui in self.interests],
            "isIndexed": self.is_indexed,
            "photoUrl": self.user.photo_url() if self.user else None,
        }
        if include_ai:
            data["aiProcessedAt"] = (
                self.ai_processed_at.isoformat() if self.ai_processed_at else None
            )
            data["aiProcessingFailed"] = self.ai_processing_failed
        return data
