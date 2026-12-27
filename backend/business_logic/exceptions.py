class DomainError(Exception):
    """Kesalahan aturan bisnis. Ditangkap di presentation layer."""
    status_code = 400
    code = "BUSINESS_ERROR"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class InvalidBookingError(DomainError):
    code = "INVALID_BOOKING"


class AuthError(DomainError):
    status_code = 401
    code = "UNAUTHORIZED"


class ForbiddenError(DomainError):
    status_code = 403
    code = "FORBIDDEN"


class NotFoundError(DomainError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(DomainError):
    status_code = 409
    code = "CONFLICT"


class SeatTakenError(ConflictError):
    code = "SEAT_TAKEN"
