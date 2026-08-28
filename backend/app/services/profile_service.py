from datetime import datetime

from app.extensions import db
from app.models.profile import Profile
from app.models.enums import ProfileStatus
from app.repositories.profile_repository import get_profile_by_user_id, set_profile_interests
from app.utils.validation import (
    require_fields,
    validate_gender,
    validate_preferred_gender,
    validate_relationship_intent,
    validate_bio,
    validate_looking_for,
    validate_interests,
    validate_date_of_birth,
)
from app.utils.errors import ValidationError, NotFoundError

REQUIRED_FIELDS = [
    "name",
    "dateOfBirth",
    "gender",
    "preferredGender",
    "relationshipIntent",
]

# Fields whose change invalidates AI extraction and embeddings, requiring re-indexing.
REINDEX_TRIGGER_FIELDS = {
    "bio",
    "lookingFor",
    "interests",
    "gender",
    "preferredGender",
    "relationshipIntent",
}


def _parse_date(value: str):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise ValidationError("dateOfBirth must be in YYYY-MM-DD format.")


def _validate_payload(data: dict) -> None:
    require_fields(data, REQUIRED_FIELDS)
    validate_gender(data["gender"])
    validate_preferred_gender(data["preferredGender"])
    validate_relationship_intent(data["relationshipIntent"])
    validate_bio(data.get("bio", ""))
    validate_looking_for(data.get("lookingFor", ""))
    if "interests" in data:
        validate_interests(data["interests"])


def create_or_update_profile(user_id: int, data: dict) -> Profile:
    _validate_payload(data)
    dob = _parse_date(data["dateOfBirth"])
    validate_date_of_birth(dob)

    interests = validate_interests(data.get("interests", []))

    profile = get_profile_by_user_id(user_id)
    needs_reindex = False

    if profile is None:
        profile = Profile(user_id=user_id)
        needs_reindex = True
        db.session.add(profile)
    else:
        for field in REINDEX_TRIGGER_FIELDS:
            incoming_key = field
            current_value = getattr(
                profile,
                {
                    "lookingFor": "looking_for",
                    "preferredGender": "preferred_gender",
                    "relationshipIntent": "relationship_intent",
                }.get(field, field),
            )
            if incoming_key == "interests":
                current_names = sorted(ui.interest.name.lower() for ui in profile.interests)
                if sorted(n.lower() for n in interests) != current_names:
                    needs_reindex = True
            elif incoming_key in data and data[incoming_key] != current_value:
                needs_reindex = True

    profile.name = data["name"].strip()
    profile.date_of_birth = dob
    profile.gender = data["gender"]
    profile.preferred_gender = data["preferredGender"]
    profile.relationship_intent = data["relationshipIntent"]
    profile.bio = data.get("bio", "").strip()
    profile.looking_for = data.get("lookingFor", "").strip()
    profile.location_city = data.get("locationCity")
    profile.location_country = data.get("locationCountry")
    profile.status = ProfileStatus.ACTIVE

    set_profile_interests(profile, interests)

    if needs_reindex:
        profile.is_indexed = False
        profile.ai_processed_at = None

    db.session.commit()
    return profile


def get_profile_or_404(user_id: int) -> Profile:
    profile = get_profile_by_user_id(user_id)
    if not profile:
        raise NotFoundError("Profile not found. Please create your profile first.")
    return profile
