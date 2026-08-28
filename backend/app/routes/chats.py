from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.auth.decorators import current_user_id
from app.services.chat_service import list_messages, send_message
from app.services.connection_service import list_connections
from app.utils.serializers import profile_summary

bp = Blueprint("chats", __name__, url_prefix="/api/chats")


@bp.get("")
@jwt_required()
def list_chats():
    user_id = current_user_id()
    connections = list_connections(user_id)
    result = []
    for connection in connections:
        data = connection.to_dict()
        data["otherUser"] = profile_summary(connection.other_user_id(user_id))
        last_message = connection.messages[-1] if connection.messages else None
        data["lastMessage"] = last_message.to_dict() if last_message else None
        result.append(data)
    return jsonify(result), 200


@bp.get("/<int:connection_id>/messages")
@jwt_required()
def get_messages(connection_id):
    messages = list_messages(current_user_id(), connection_id)
    return jsonify([m.to_dict() for m in messages]), 200


@bp.post("/<int:connection_id>/messages")
@jwt_required()
def post_message(connection_id):
    data = request.get_json(silent=True) or {}
    message = send_message(current_user_id(), connection_id, data.get("content", ""))
    return jsonify(message.to_dict()), 201
