from app.models.user import User
from app.repositories.profile_repository import get_profile_by_user_id


def profile_summary(user_id: int) -> dict | None:
    profile = get_profile_by_user_id(user_id)
    if not profile:
        return None
    user = User.query.get(user_id)
    return {
        "userId": profile.user_id,
        "name": profile.name,
        "age": profile.age(),
        "photoUrl": user.photo_url() if user else None,
    }
