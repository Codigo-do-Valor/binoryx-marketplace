"""Custom exceptions."""

from typing import Optional


class ApplicationException(Exception):
    """Base application exception."""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        detail: str,
    ):
        self.status_code = status_code
        self.error_code = error_code
        self.detail = detail
        super().__init__(detail)


class AuthenticationException(ApplicationException):
    """Authentication error (401)."""

    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(401, "AUTHENTICATION_ERROR", detail)


class AuthorizationException(ApplicationException):
    """Authorization error (403)."""

    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(403, "AUTHORIZATION_ERROR", detail)


class NotFoundException(ApplicationException):
    """Resource not found (404)."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(404, "NOT_FOUND", detail)


class BadRequestException(ApplicationException):
    """Bad request (400)."""

    def __init__(self, detail: str = "Bad request"):
        super().__init__(400, "BAD_REQUEST", detail)


class ConflictException(ApplicationException):
    """Resource conflict (409)."""

    def __init__(self, detail: str = "Resource conflict"):
        super().__init__(409, "CONFLICT", detail)


class InternalServerException(ApplicationException):
    """Internal server error (500)."""

    def __init__(self, detail: str = "Internal server error"):
        super().__init__(500, "INTERNAL_ERROR", detail)
