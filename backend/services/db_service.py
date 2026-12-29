"""
Database service module for PostgreSQL connections using SQLAlchemy.

This module provides utilities for connecting to a PostgreSQL database
with SQLAlchemy, including connection pooling, session management,
and context managers for proper resource management.
"""

import os
import ssl
from typing import Any, AsyncGenerator, Dict, Optional, Tuple
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
    AsyncEngine
)
from loguru import logger


def get_database_url_and_connect_args() -> Tuple[str, Dict[str, Any]]:
    """Normalize DATABASE_URL for SQLAlchemy + asyncpg (including Neon SSL URLs)."""
    raw_url = os.getenv("DATABASE_URL", "postgresql://postgres:admin123@localhost:5432/Tripify")
    if raw_url.startswith("postgres://"):
        raw_url = raw_url.replace("postgres://", "postgresql+asyncpg://", 1)
    elif raw_url.startswith("postgresql://"):
        raw_url = raw_url.replace("postgresql://", "postgresql+asyncpg://", 1)

    parsed = urlparse(raw_url)
    query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))

    connect_args: Dict[str, Any] = {}
    sslmode = query_params.pop("sslmode", "").lower()
    query_params.pop("channel_binding", None)

    if sslmode in {"require", "verify-ca", "verify-full"}:
        if sslmode == "require":
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode = ssl.CERT_NONE
            connect_args["ssl"] = ctx
        else:
            connect_args["ssl"] = True
    elif sslmode == "disable":
        connect_args["ssl"] = False

    cleaned_url = urlunparse(parsed._replace(query=urlencode(query_params)))
    return cleaned_url, connect_args


def get_database_url() -> str:
    url, _ = get_database_url_and_connect_args()
    return url


# Global engine and session factory
_engine: Optional[AsyncEngine] = None
_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


async def initialize_db_pool(pool_size: int = 10, max_overflow: int = 20) -> None:
    """Initialize the SQLAlchemy engine and session factory."""
    global _engine, _session_factory
    if _engine is not None:
        return

    logger.info("Initializing SQLAlchemy engine and session factory")

    try:
        db_url, connect_args = get_database_url_and_connect_args()
        _engine = create_async_engine(
            db_url,
            echo=False,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_pre_ping=True,
            connect_args=connect_args,
        )

        _session_factory = async_sessionmaker(
            _engine,
            expire_on_commit=False,
            autoflush=False,
        )

        # Test the connection
        async with _session_factory() as session:
            await session.execute(text("SELECT 1"))

        logger.info("SQLAlchemy engine and session factory initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize SQLAlchemy engine and session factory: {e}")
        raise


async def close_db_pool() -> None:
    """Close the SQLAlchemy engine and connection pool."""
    global _engine, _session_factory
    if _engine is not None:
        logger.info("Closing SQLAlchemy engine and connection pool")
        await _engine.dispose()
        _engine = None
        _session_factory = None


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get a SQLAlchemy session for database operations."""
    if _session_factory is None:
        await initialize_db_pool()

    async with _session_factory() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session operation failed: {e}")
            raise


async def execute_query(query: str, params: Optional[Dict[str, Any]] = None) -> list:
    """Execute a database query and return results."""
    async with get_db_session() as session:
        try:
            result = await session.execute(text(query), params or {})
            try:
                return result.fetchall()
            except Exception:
                return []
        except Exception as e:
            logger.error(f"Failed to execute query: {e}")
            raise
