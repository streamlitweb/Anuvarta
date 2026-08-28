import cloudinary.uploader
from flask import Blueprint, current_app, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from app.ai.face_service import FaceService
from app.auth.decorators import current_user_id
from app.extensions import db
from app.models.user import User
from app.utils.validation import validate_email_format, validate_password_strength, validate_photo_file
from app.utils.errors import ValidationError, ConflictError, UnauthorizedError, FaceMismatchError

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _get_face_service() -> FaceService:
    return FaceService(
        current_app.config["FACE_DETECTOR_MODEL_PATH"],
        current_app.config["FACE_RECOGNIZER_MODEL_PATH"],
    )


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = validate_email_format(data.get("email", "").strip().lower())
    password = data.get("password", "")
    validate_password_strength(password)

    if User.query.filter_by(email=email).first():
        raise ConflictError("An account with this email already exists.")

    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({"accessToken": token, "user": user.to_public_dict()}), 201


@bp.post("/photo")
@jwt_required()
def upload_photo():
    user = User.query.get(current_user_id())
    if not user:
        raise UnauthorizedError("User not found.")

    photo = request.files.get("photo")
    validate_photo_file(photo)

    image_bytes = photo.read()
    embedding = _get_face_service().process_upload(image_bytes)

    previous_public_id = user.photo_public_id

    upload_result = cloudinary.uploader.upload(image_bytes, folder="profile_photos")

    if previous_public_id:
        cloudinary.uploader.destroy(previous_public_id)

    user.photo_filename = upload_result["secure_url"]
    user.photo_public_id = upload_result["public_id"]
    user.set_face_embedding(embedding)
    db.session.commit()

    return jsonify(user.to_public_dict()), 200


@bp.post("/login")
def login():
    if request.form:
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password", "")
        photo = request.files.get("photo")
    else:
        data = request.get_json(silent=True) or {}
        email = (data.get("email") or "").strip().lower()
        password = data.get("password", "")
        photo = None

    if not email or not password:
        raise ValidationError("Email and password are required.")

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        raise UnauthorizedError("Invalid email or password.")
    if not user.is_active:
        raise UnauthorizedError("This account has been deactivated.")

    if user.has_face_enrolled():
        if not photo:
            raise ValidationError("A live photo is required to log in on this account.")
        live_embedding = _get_face_service().process_upload(photo.read())
        threshold = current_app.config["FACE_MATCH_THRESHOLD"]
        if not _get_face_service().matches(live_embedding, user.get_face_embedding(), threshold):
            raise FaceMismatchError("Face does not match our records for this account.")

    token = create_access_token(identity=str(user.id))
    return jsonify({"accessToken": token, "user": user.to_public_dict()}), 200


@bp.get("/me")
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        raise UnauthorizedError("User not found.")
    return jsonify(user.to_public_dict()), 200
