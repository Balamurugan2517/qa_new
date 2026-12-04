"""Centralized error handling framework (ERR-001 through ERR-018)."""
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class ErrorCode(str, Enum):
    ERR_001 = "ERR-001"  # Configuration
    ERR_002 = "ERR-002"  # Authentication
    ERR_003 = "ERR-003"  # Authorization
    ERR_004 = "ERR-004"  # Network
    ERR_005 = "ERR-005"  # HTTP
    ERR_006 = "ERR-006"  # Database
    ERR_007 = "ERR-007"  # Storage
    ERR_008 = "ERR-008"  # Browser
    ERR_009 = "ERR-009"  # Test
    ERR_010 = "ERR-010"  # Security
    ERR_011 = "ERR-011"  # Dependency
    ERR_012 = "ERR-012"  # Version
    ERR_013 = "ERR-013"  # Queue
    ERR_014 = "ERR-014"  # Resource
    ERR_015 = "ERR-015"  # Reporting
    ERR_016 = "ERR-016"  # AI
    ERR_017 = "ERR-017"  # Integration
    ERR_018 = "ERR-018"  # Internal


ERROR_CATEGORIES = {
    ErrorCode.ERR_001: "CONFIGURATION",
    ErrorCode.ERR_002: "AUTHENTICATION",
    ErrorCode.ERR_003: "AUTHORIZATION",
    ErrorCode.ERR_004: "NETWORK",
    ErrorCode.ERR_005: "HTTP",
    ErrorCode.ERR_006: "DATABASE",
    ErrorCode.ERR_007: "STORAGE",
    ErrorCode.ERR_008: "BROWSER",
    ErrorCode.ERR_009: "TEST",
    ErrorCode.ERR_010: "SECURITY",
    ErrorCode.ERR_011: "DEPENDENCY",
    ErrorCode.ERR_012: "VERSION",
    ErrorCode.ERR_013: "QUEUE",
    ErrorCode.ERR_014: "RESOURCE",
    ErrorCode.ERR_015: "REPORTING",
    ErrorCode.ERR_016: "AI",
    ErrorCode.ERR_017: "INTEGRATION",
    ErrorCode.ERR_018: "INTERNAL",
}


class UWTPException(Exception):
    """Structured domain exception for UWTP."""

    def __init__(
        self,
        error_code: ErrorCode,
        message: str,
        status_code: int = 400,
        retryable: bool = False,
        correlation_id: Optional[str] = None,
    ):
        self.error_code = error_code
        self.category = ERROR_CATEGORIES.get(error_code, "INTERNAL")
        self.message = message
        self.status_code = status_code
        self.retryable = retryable
        self.correlation_id = correlation_id or f"req-{uuid.uuid4().hex[:12]}"
        super().__init__(message)

    def to_dict(self) -> dict:
        return {
            "error_code": self.error_code.value,
            "category": self.category,
            "message": self.message,
            "correlation_id": self.correlation_id,
            "retryable": self.retryable,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized exception handlers without leaking stack traces."""

    @app.exception_handler(UWTPException)
    async def uwtp_exception_handler(_request: Request, exc: UWTPException):
        return JSONResponse(status_code=exc.status_code, content=exc.to_dict())

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, _exc: Exception):
        err = UWTPException(
            error_code=ErrorCode.ERR_018,
            message="An unexpected internal error occurred.",
            status_code=500,
            retryable=False,
        )
        return JSONResponse(status_code=500, content=err.to_dict())
