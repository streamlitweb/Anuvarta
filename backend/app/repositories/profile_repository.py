from app.extensions import db
from app.models.profile import Profile
from app.models.interest import Interest, UserInterest


def get_profile_by_user_id(user_id: int) -> Profile | None:
    return Profile.query.filter_by(user_id=user_id).first()


def get_or_create_interests(names: list[str]) -> list[Interest]:
    interests = []
    for raw_name in names:
        name = raw_name.strip()
        # Case-insensitive dedupe so "Hiking" and "hiking" aren't stored twice.
        existing = Interest.query.filter(db.func.lower(Interest.name) == name.lower()).first()
        if existing:
            interests.append(existing)
        else:
            new_interest = Interest(name=name)
            db.session.add(new_interest)
            db.session.flush()
            interests.append(new_interest)
    return interests


def set_profile_interests(profile: Profile, interest_names: list[str]) -> None:
    UserInterest.query.filter_by(profile_id=profile.id).delete()
    interests = get_or_create_interests(interest_names)
    for interest in interests:
        db.session.add(UserInterest(profile_id=profile.id, interest_id=interest.id))
