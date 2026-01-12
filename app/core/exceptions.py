"""
Custom exceptions and exception handlers
"""
from typing import Any, Dict, Optional
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import HTTPException


class AuthenticationError(HTTPException):
    """Custom authentication error"""
    def __init__(
        self,
        detail: str = "Authentication required",
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers=headers or {"WWW-Authenticate": "Bearer"}
        )


class AuthorizationError(HTTPException):
    """Custom authorization error"""
    def __init__(
        self,
        detail: str = "Insufficient permissions",
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            headers=headers
        )


async def authentication_exception_handler(
    request: Request,
    exc: HTTPException
) -> JSONResponse:
    """
    Global handler for authentication errors (401).
    Returns consistent error response format.
    """
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "error": {
                "code": "AUTHENTICATION_ERROR",
                "message": exc.detail or "Authentication required",
                "type": "authentication",
                "status_code": 401
            }
        },
        headers=exc.headers or {"WWW-Authenticate": "Bearer"}
    )


async def authorization_exception_handler(
    request: Request,
    exc: HTTPException
) -> JSONResponse:
    """
    Global handler for authorization errors (403).
    Returns consistent error response format.
    """
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={
            "error": {
                "code": "AUTHORIZATION_ERROR",
                "message": exc.detail or "Insufficient permissions",
                "type": "authorization",
                "status_code": 403
            }
        },
        headers=exc.headers
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Global handler for validation errors (422).
    Returns consistent error response format with field-level errors.
    """
    errors = []
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error.get("loc", []))
        errors.append({
            "field": field_path,
            "message": error.get("msg"),
            "type": error.get("type"),
            "input": error.get("input")
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "type": "validation",
                "status_code": 422,
                "details": errors
            }
        }
    )


async def http_exception_handler(
    request: Request,
    exc: HTTPException
) -> JSONResponse:
    """
    Global handler for HTTP exceptions.
    Returns consistent error response format for all HTTP errors.
    """
    # Determine error type based on status code
    if exc.status_code == status.HTTP_401_UNAUTHORIZED:
        error_type = "authentication"
        error_code = "AUTHENTICATION_ERROR"
    elif exc.status_code == status.HTTP_403_FORBIDDEN:
        error_type = "authorization"
        error_code = "AUTHORIZATION_ERROR"
    elif exc.status_code == status.HTTP_404_NOT_FOUND:
        error_type = "not_found"
        error_code = "NOT_FOUND"
    elif exc.status_code == status.HTTP_400_BAD_REQUEST:
        error_type = "bad_request"
        error_code = "BAD_REQUEST"
    elif exc.status_code == status.HTTP_409_CONFLICT:
        error_type = "conflict"
        error_code = "CONFLICT"
    else:
        error_type = "http_error"
        error_code = "HTTP_ERROR"
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": error_code,
                "message": exc.detail or "An error occurred",
                "type": error_type,
                "status_code": exc.status_code
            }
        },
        headers=exc.headers
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Global handler for unhandled exceptions.
    Returns consistent error response format.
    """
    # Log the exception here in production
    # logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred",
                "type": "server_error",
                "status_code": 500
            }
        }
    )
