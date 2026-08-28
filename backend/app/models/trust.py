from app.extensions import db
from app.models.mixins import TimestampMixin
from app.models.enums import TrustLevel


class ProfileTrust(db.Model, TimestampMixin):
    """Application-level profile quality/trust signal.

    This is NOT identity verification. It reflects signals such as email
    verification, profile completeness, and basic content-quality heuristics
    (optionally assisted by Groq for bio-quality analysis).
    """

    __tablename__ = "profile_trust"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)

    score = db.Column(db.Integer, nullable=False, default=0)  # 0-100
    level = db.Column(db.String(20), nullable=False, default=TrustLevel.LOW)

    email_verified_signal = db.Column(db.Boolean, default=False, nullable=False)
    profile_complete_signal = db.Column(db.Boolean, default=False, nullable=False)
    bio_quality_signal = db.Column(db.Boolean, default=False, nullable=False)
    account_age_signal = db.Column(db.Boolean, default=False, nullable=False)

    last_evaluated_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "level": self.level,
            "signals": {
                "emailVerified": self.email_verified_signal,
                "profileComplete": self.profile_complete_signal,
                "bioQuality": self.bio_quality_signal,
                "accountAge": self.account_age_signal,
            },
            "lastEvaluatedAt": self.last_evaluated_at.isoformat()
            if self.last_evaluated_at
            else None,
        }
