import os
import re
from datetime import date

from flask import current_app
from email_validator import validate_email, EmailNotValidError

from app.models.enums import Gender, PreferredGender, RelationshipIntent
from app.utils.errors import ValidationError

PASSWORD_MIN_LENGTH = 8
BIO_MAX_LENGTH = 2000
LOOKING_FOR_MAX_LENGTH = 2000
MIN_INTERESTS = 1
MAX_INTERESTS = 20
INTEREST_NAME_MAX_LENGTH = 40
MESSAGE_MAX_LENGTH = 4000
MIN_AGE = 18

ALLOWED_PHOTO_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_PHOTO_MIME_TYPES = {"image/jpeg", "image/png"}


def validate_email_format(email: str) -> str:
    if not email:
        raise ValidationError("Email is required.")
    try:
        result = validate_email(email, check_deliverability=False)
        return result.normalized
    except EmailNotValidError as exc:
        raise ValidationError(f"Invalid email address: {exc}")


def validate_password_strength(password: str) -> None:
    if not password or len(password) < PASSWORD_MIN_LENGTH:
        raise ValidationError(
            f"Password must be at least {PASSWORD_MIN_LENGTH} characters long."
        )
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        raise ValidationError("Password must contain both letters and numbers.")


def validate_date_of_birth(dob: date) -> None:
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    if age < MIN_AGE:
        raise ValidationError(f"You must be at least {MIN_AGE} years old.")
    if age > 120:
        raise ValidationError("Invalid date of birth.")


def validate_gender(value: str) -> None:
    if value not in Gender.ALL:
        raise ValidationError(f"Invalid gender. Must be one of: {', '.join(Gender.ALL)}")


def validate_preferred_gender(value: str) -> None:
    if value not in PreferredGender.ALL:
        raise ValidationError(
            f"Invalid preferred gender. Must be one of: {', '.join(PreferredGender.ALL)}"
        )


def validate_relationship_intent(value: str) -> None:
    if value not in RelationshipIntent.ALL:
        raise ValidationError(
            f"Invalid relationship intent. Must be one of: {', '.join(RelationshipIntent.ALL)}"
        )


def validate_bio(value: str) -> None:
    if value and len(value) > BIO_MAX_LENGTH:
        raise ValidationError(f"Bio must be at most {BIO_MAX_LENGTH} characters.")


def validate_looking_for(value: str) -> None:
    if value and len(value) > LOOKING_FOR_MAX_LENGTH:
        raise ValidationError(
            f"Looking-for description must be at most {LOOKING_FOR_MAX_LENGTH} characters."
        )


def validate_interests(interests: list) -> list:
    if not isinstance(interests, list) or len(interests) < MIN_INTERESTS:
        raise ValidationError(f"At least {MIN_INTERESTS} interest is required.")
    if len(interests) > MAX_INTERESTS:
        raise ValidationError(f"At most {MAX_INTERESTS} interests are allowed.")
    cleaned = []
    for raw in interests:
        name = str(raw).strip()
        if not name or len(name) > INTEREST_NAME_MAX_LENGTH:
            raise ValidationError(
                f"Each interest must be 1-{INTEREST_NAME_MAX_LENGTH} characters."
            )
        cleaned.append(name)
    return cleaned


def validate_message_content(content: str) -> None:
    if not content or not content.strip():
        raise ValidationError("Message content is required.")
    if len(content) > MESSAGE_MAX_LENGTH:
        raise ValidationError(f"Message must be at most {MESSAGE_MAX_LENGTH} characters.")


def validate_photo_file(file_storage) -> None:
    if file_storage is None or not file_storage.filename:
        raise ValidationError("A photo is required.")

    extension = file_storage.filename.rsplit(".", 1)[-1].lower() if "." in file_storage.filename else ""
    if extension not in ALLOWED_PHOTO_EXTENSIONS:
        raise ValidationError(
            f"Photo must be one of: {', '.join(sorted(ALLOWED_PHOTO_EXTENSIONS))}."
        )
    if file_storage.mimetype not in ALLOWED_PHOTO_MIME_TYPES:
        raise ValidationError("Photo must be a JPEG or PNG image.")

    file_storage.stream.seek(0, os.SEEK_END)
    size = file_storage.stream.tell()
    file_storage.stream.seek(0)
    max_size = current_app.config["MAX_PHOTO_SIZE_BYTES"]
    if size == 0:
        raise ValidationError("Photo file is empty.")
    if size > max_size:
        raise ValidationError(f"Photo must be at most {max_size // (1024 * 1024)}MB.")


def require_fields(data: dict, fields: list) -> None:
    missing = [f for f in fields if data.get(f) in (None, "")]
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(missing)}")
