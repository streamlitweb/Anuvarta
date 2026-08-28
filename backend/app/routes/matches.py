from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.auth.decorators import current_user_id
from app.matching.matching_service import get_top_matches
from app.utils.errors import NotFoundError

bp = Blueprint("matches", __name__, url_prefix="/api/matches")


@bp.get("")
@jwt_required()
def list_matches():
    matches = get_top_matches(current_user_id())
    return jsonify({"matches": matches}), 200


@bp.get("/<int:candidate_user_id>")
@jwt_required()
def match_detail(candidate_user_id):
    matches = get_top_matches(current_user_id())
    match = next((m for m in matches if m["userId"] == candidate_user_id), None)
    if not match:
        raise NotFoundError(
            "This user is not currently in your top matches. "
            "Compatibility details are only computed for ranked candidates."
        )
    return jsonify(match), 200
