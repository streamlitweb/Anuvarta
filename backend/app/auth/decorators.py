from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity


def current_user_id() -> int:
    """Returns the authenticated user's id from the JWT. Never trust a
    userId supplied by the client for ownership/authorization checks."""
    return int(get_jwt_identity())


def jwt_required_custom(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        return fn(*args, **kwargs)

    return wrapper
