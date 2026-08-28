import shutil

import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db as _db
from app.models.enums import Gender, PreferredGender, ProfileStatus, RelationshipIntent
from app.models.profile import Profile
from app.models.user import User


@pytest.fixture()
def app():
    application = create_app(TestConfig)
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()
    shutil.rmtree(TestConfig.CHROMA_PERSIST_DIRECTORY, ignore_errors=True)
    shutil.rmtree(TestConfig.UPLOAD_FOLDER, ignore_errors=True)


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def db(app):
    return _db


def make_user_with_profile(
    db_session,
    email: str,
    *,
    gender=Gender.FEMALE,
    preferred_gender=PreferredGender.MALE,
    relationship_intent=RelationshipIntent.DATING,
    status=ProfileStatus.ACTIVE,
    is_active=True,
    name="Test User",
    dob=None,
):
    from datetime import date

    user = User(email=email, is_active=is_active)
    user.set_password("Password123!")
    db_session.session.add(user)
    db_session.session.flush()

    profile = Profile(
        user_id=user.id,
        name=name,
        date_of_birth=dob or date(1995, 1, 1),
        gender=gender,
        preferred_gender=preferred_gender,
        relationship_intent=relationship_intent,
        bio="A bio.",
        looking_for="Someone nice.",
        status=status,
        is_indexed=True,
    )
    db_session.session.add(profile)
    db_session.session.commit()
    return user, profile


def make_user_with_face(db_session, email: str, embedding: list[float] | None = None):
    user = User(email=email)
    user.set_password("Password123!")
    user.photo_filename = "test-photo.jpg"
    user.set_face_embedding(embedding if embedding is not None else [0.1] * 128)
    db_session.session.add(user)
    db_session.session.commit()
    return user
