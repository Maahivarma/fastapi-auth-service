"""
Application startup checks and validations
"""
import logging
from typing import Dict, Any

from app.core.config import settings
from app.database.base import engine, SessionLocal
from app.core.security import pwd_context

logger = logging.getLogger(__name__)


def check_database_connectivity() -> Dict[str, Any]:
    """
    Check database connectivity and return status.
    
    Returns:
        Dictionary with connection status and details
    """
    try:
        from sqlalchemy import text
        
        # Try to connect to database
        with engine.connect() as connection:
            # Execute a simple query
            result = connection.execute(text("SELECT 1"))
            result.fetchone()
        
        db_display = settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL
        logger.info(f"Database connection successful: {db_display}")
        return {
            "status": "connected",
            "database_url": db_display,
            "database_type": "PostgreSQL" if settings.DATABASE_URL.startswith("postgresql") else "SQLite"
        }
    except Exception as e:
        db_display = settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL
        logger.error(f"Database connection failed: {str(e)}")
        return {
            "status": "failed",
            "error": str(e),
            "database_url": db_display
        }


def validate_security_config() -> Dict[str, Any]:
    """
    Validate security configuration settings.
    
    Returns:
        Dictionary with validation results
    """
    issues = []
    warnings = []
    
    # Check SECRET_KEY
    if not settings.SECRET_KEY or settings.SECRET_KEY == "dev-secret-key-change-in-production":
        warnings.append("SECRET_KEY is using default value. Change it in production!")
    elif len(settings.SECRET_KEY) < 32:
        warnings.append("SECRET_KEY is too short. Recommended: at least 32 characters")
    
    # Check BCRYPT_ROUNDS
    if settings.BCRYPT_ROUNDS < 10:
        warnings.append(f"BCRYPT_ROUNDS ({settings.BCRYPT_ROUNDS}) is below recommended minimum (10)")
    elif settings.BCRYPT_ROUNDS > 14:
        warnings.append(f"BCRYPT_ROUNDS ({settings.BCRYPT_ROUNDS}) is high and may impact performance")
    
    # Check token expiration
    if settings.ACCESS_TOKEN_EXPIRE_MINUTES < 5:
        warnings.append("ACCESS_TOKEN_EXPIRE_MINUTES is very short (< 5 minutes)")
    elif settings.ACCESS_TOKEN_EXPIRE_MINUTES > 1440:  # 24 hours
        warnings.append("ACCESS_TOKEN_EXPIRE_MINUTES is very long (> 24 hours)")
    
    if settings.REFRESH_TOKEN_EXPIRE_DAYS < 1:
        issues.append("REFRESH_TOKEN_EXPIRE_DAYS must be at least 1")
    elif settings.REFRESH_TOKEN_EXPIRE_DAYS > 90:
        warnings.append("REFRESH_TOKEN_EXPIRE_DAYS is very long (> 90 days)")
    
    # Check algorithm
    if settings.ALGORITHM not in ["HS256", "HS384", "HS512"]:
        warnings.append(f"JWT algorithm {settings.ALGORITHM} may not be supported")
    
    # Test password hashing
    try:
        test_hash = pwd_context.hash("test_password")
        if not pwd_context.verify("test_password", test_hash):
            issues.append("Password hashing verification failed")
    except Exception as e:
        issues.append(f"Password hashing test failed: {str(e)}")
    
    result = {
        "status": "valid" if not issues else "invalid",
        "issues": issues,
        "warnings": warnings
    }
    
    if issues:
        logger.error(f"Security configuration issues: {issues}")
    if warnings:
        logger.warning(f"Security configuration warnings: {warnings}")
    if not issues and not warnings:
        logger.info("Security configuration validated successfully")
    
    return result


def check_database_tables() -> Dict[str, Any]:
    """
    Check if required database tables exist.
    
    Returns:
        Dictionary with table check results
    """
    try:
        from sqlalchemy import inspect
        from app.database.base import Base
        
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        # Expected tables
        expected_tables = ["users", "roles", "token_blacklist"]
        missing_tables = [table for table in expected_tables if table not in existing_tables]
        
        if missing_tables:
            logger.warning(f"Missing database tables: {missing_tables}")
            return {
                "status": "incomplete",
                "existing_tables": existing_tables,
                "missing_tables": missing_tables
            }
        else:
            logger.info(f"All required database tables exist: {existing_tables}")
            return {
                "status": "complete",
                "existing_tables": existing_tables
            }
    except Exception as e:
        logger.error(f"Database table check failed: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


def perform_startup_checks() -> Dict[str, Any]:
    """
    Perform all startup checks and return summary.
    
    Returns:
        Dictionary with all startup check results
    """
    logger.info("=" * 50)
    logger.info("Starting application startup checks...")
    logger.info("=" * 50)
    
    results = {
        "database": check_database_connectivity(),
        "security": validate_security_config(),
        "tables": check_database_tables()
    }
    
    # Determine overall status
    all_checks_passed = (
        results["database"]["status"] == "connected" and
        results["security"]["status"] == "valid" and
        results["tables"]["status"] in ["complete", "incomplete"]  # incomplete is OK, tables can be created later
    )
    
    results["overall_status"] = "ready" if all_checks_passed else "not_ready"
    
    logger.info("=" * 50)
    if all_checks_passed:
        logger.info("✓ All startup checks passed. Application is ready.")
    else:
        logger.warning("⚠ Some startup checks failed. Review the logs above.")
    logger.info("=" * 50)
    
    return results
