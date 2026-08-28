class AppError(Exception):
    """Base class for application errors that map to clean API responses."""

    status_code = 400
    code = None

    def __init__(self, message: str, status_code: int = None, details: dict = None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.details = details or {}

    def to_dict(self) -> dict:
        body = {"error": self.message}
        if self.code:
            body["code"] = self.code
        if self.details:
            body["details"] = self.details
        return body


class ValidationError(AppError):
    status_code = 422


class NotFoundError(AppError):
    status_code = 404


class UnauthorizedError(AppError):
    status_code = 401


class ForbiddenError(AppError):
    status_code = 403


class ConflictError(AppError):
    status_code = 409


class AIServiceError(AppError):
    status_code = 502


class FaceMismatchError(AppError):
    status_code = 401
    code = "face_mismatch"
