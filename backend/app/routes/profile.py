from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.auth.decorators import current_user_id
from app.services.profile_service import create_or_update_profile, get_profile_or_404
from app.services.ai_processing_service import process_profile_with_ai, get_ai_extraction
from app.services.indexing_service import reindex_profile
from app.utils.errors import AIServiceError

bp = Blueprint("profile", __name__, url_prefix="/api/profile")


@bp.get("")
@jwt_required()
def get_my_profile():
    profile = get_profile_or_404(current_user_id())
    return jsonify(profile.to_dict(include_ai=True)), 200


@bp.put("")
@jwt_required()
def update_my_profile():
    data = request.get_json(silent=True) or {}
    profile = create_or_update_profile(current_user_id(), data)
    return jsonify(profile.to_dict(include_ai=True)), 200


@bp.post("/process-ai")
@jwt_required()
def process_ai():
    try:
        result = process_profile_with_ai(current_user_id())
    except AIServiceError as exc:
        return jsonify({"error": exc.message, "canRetry": True}), exc.status_code
    return jsonify({"extracted": result}), 200


@bp.get("/ai-extraction")
@jwt_required()
def get_extraction():
    profile = get_profile_or_404(current_user_id())
    return jsonify({"extracted": get_ai_extraction(profile)}), 200


@bp.post("/reindex")
@jwt_required()
def reindex():
    result = reindex_profile(current_user_id())
    return jsonify(result), 200
