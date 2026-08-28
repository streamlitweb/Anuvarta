from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from app.auth.decorators import current_user_id
from app.utils.serializers import profile_summary
from app.services.connection_service import (
    accept_connection_request,
    cancel_connection_request,
    decline_connection_request,
    list_connections,
    list_incoming_requests,
    list_outgoing_requests,
    send_connection_request,
)

bp = Blueprint("connections", __name__, url_prefix="/api/connections")


def _request_with_profiles(connection_request) -> dict:
    data = connection_request.to_dict()
    data["sender"] = profile_summary(connection_request.sender_id)
    data["receiver"] = profile_summary(connection_request.receiver_id)
    return data


def _connection_with_profile(connection, viewer_id: int) -> dict:
    data = connection.to_dict()
    other_user_id = connection.other_user_id(viewer_id)
    data["otherUser"] = profile_summary(other_user_id)
    return data


@bp.post("")
@jwt_required()
def create_connection_request():
    data = request.get_json(silent=True) or {}
    receiver_id = data.get("receiverId")
    connection_request = send_connection_request(current_user_id(), receiver_id)
    return jsonify(_request_with_profiles(connection_request)), 201


@bp.get("")
@jwt_required()
def get_requests_and_connections():
    user_id = current_user_id()
    return jsonify(
        {
            "incomingRequests": [_request_with_profiles(r) for r in list_incoming_requests(user_id)],
            "outgoingRequests": [_request_with_profiles(r) for r in list_outgoing_requests(user_id)],
            "connections": [_connection_with_profile(c, user_id) for c in list_connections(user_id)],
        }
    ), 200


@bp.post("/<int:request_id>/accept")
@jwt_required()
def accept(request_id):
    connection = accept_connection_request(current_user_id(), request_id)
    return jsonify(_connection_with_profile(connection, current_user_id())), 200


@bp.post("/<int:request_id>/decline")
@jwt_required()
def decline(request_id):
    connection_request = decline_connection_request(current_user_id(), request_id)
    return jsonify(_request_with_profiles(connection_request)), 200


@bp.post("/<int:request_id>/cancel")
@jwt_required()
def cancel(request_id):
    connection_request = cancel_connection_request(current_user_id(), request_id)
    return jsonify(_request_with_profiles(connection_request)), 200
