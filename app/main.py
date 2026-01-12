"""
FastAPI Auth Service - Main Application Entry Point
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exceptions import (
    authentication_exception_handler,
    authorization_exception_handler,
    validation_exception_handler,
    http_exception_handler,
    general_exception_handler
)
from app.core.logging_config import setup_logging, get_logger
from app.core.startup import perform_startup_checks
from app.api.v1.api import api_router

# Setup logging
setup_logging(log_level="INFO", log_file="logs/app.log")
logger = get_logger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
    ## FastAPI Authentication Service API
    
    A production-ready authentication service with JWT-based authentication and role-based access control.
    
    ### Authentication
    
    This API uses JWT (JSON Web Tokens) for authentication. To authenticate:
    
    1. **Register** a new user or **Login** with existing credentials
    2. Receive `access_token` and `refresh_token` in the response
    3. Use the `access_token` in the Authorization header: `Bearer <access_token>`
    4. Use the `refresh_token` to get a new access token when it expires
    
    ### Authorization
    
    The API supports role-based access control with three roles:
    - **USER**: Regular user with basic access
    - **MANAGER**: Manager with elevated permissions
    - **ADMIN**: Administrator with full access
    
    ### Security
    
    - All passwords are hashed using bcrypt
    - JWT tokens include expiration and versioning for logout invalidation
    - Token versioning ensures logged-out users cannot reuse old tokens
    
    ### Error Handling
    
    All errors follow a consistent format:
    ```json
    {
      "error": {
        "code": "ERROR_CODE",
        "message": "Error message",
        "type": "error_type",
        "status_code": 401
      }
    }
    ```
    """,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)


def custom_openapi():
    """
    Custom OpenAPI schema with JWT Bearer authentication support.
    """
    from fastapi.openapi.utils import get_openapi
    
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        description=app.description,
        routes=app.routes,
    )
    
    # Add JWT Bearer authentication to OpenAPI schema
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}
    
    openapi_schema["components"]["securitySchemes"] = {
        "Bearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter JWT token obtained from login endpoint. Format: Bearer <token>"
        }
    }
    
    # Add security requirements to protected endpoints
    # This will be handled by the dependencies, but we can also set default security
    if "security" not in openapi_schema:
        # Don't set default security - let each endpoint specify it via dependencies
        pass
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


# Override OpenAPI schema with custom one
app.openapi = custom_openapi

# Register global exception handlers
# Order matters: more specific handlers should be registered first

# Validation errors (422) - Most specific, register first
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    """Handle 422 validation errors"""
    return await validation_exception_handler(request, exc)

# HTTP exceptions - Register before general Exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler_wrapper(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent format"""
    # Route to specific handlers based on status code
    if exc.status_code == 401:
        return await authentication_exception_handler(request, exc)
    elif exc.status_code == 403:
        return await authorization_exception_handler(request, exc)
    else:
        return await http_exception_handler(request, exc)

# Unhandled exceptions (500) - Most general, register last
@app.exception_handler(Exception)
async def general_handler(request: Request, exc: Exception):
    """Handle unhandled exceptions"""
    return await general_exception_handler(request, exc)

# Set up CORS
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.
    Performs database connectivity and security configuration checks.
    """
    logger.info("Starting FastAPI Auth Service...")
    logger.info(f"Version: {settings.VERSION}")
    logger.info(f"Environment: {settings.DATABASE_URL.split('://')[0] if '://' in settings.DATABASE_URL else 'unknown'}")
    
    # Perform startup checks
    startup_results = perform_startup_checks()
    
    if startup_results["overall_status"] != "ready":
        logger.error("Application startup checks failed. Some features may not work correctly.")
        # In production, you might want to raise an exception here
        # raise RuntimeError("Startup checks failed")
    else:
        logger.info("Application started successfully and is ready to accept requests.")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Application shutdown event handler.
    """
    logger.info("Shutting down FastAPI Auth Service...")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FastAPI Auth Service",
        "version": settings.VERSION,
        "docs": f"{settings.API_V1_STR}/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
