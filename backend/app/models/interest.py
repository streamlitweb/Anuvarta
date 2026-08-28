from app.extensions import db
from app.models.mixins import TimestampMixin


class Interest(db.Model, TimestampMixin):
    __tablename__ = "interests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)


class UserInterest(db.Model):
    __tablename__ = "user_interests"

    id = db.Column(db.Integer, primary_key=True)
    profile_id = db.Column(db.Integer, db.ForeignKey("profiles.id"), nullable=False)
    interest_id = db.Column(db.Integer, db.ForeignKey("interests.id"), nullable=False)

    interest = db.relationship("Interest")

    __table_args__ = (
        db.UniqueConstraint("profile_id", "interest_id", name="uq_profile_interest"),
    )
