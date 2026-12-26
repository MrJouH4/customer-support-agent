"""Async SQLAlchemy access to the support database."""

from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import get_settings


@lru_cache
def _session_factory() -> async_sessionmaker:
    engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_order_summary(order_id: str, customer_id: str) -> str | None:
    """Return a compact order summary, or None when no order matches."""
    async with _session_factory()() as session:
        result = await session.execute(
            text(
                """
                SELECT o.id, o.status, o.created_at, o.shipping_address,
                       u.email, t.status AS payment_status
                FROM orders AS o
                JOIN users AS u ON u.id = o.user_id
                LEFT JOIN transactions AS t ON t.order_id = o.id
                WHERE o.id = :order_id and u.id = :customer_id
                LIMIT 1
                """
            ),
            {"order_id": order_id, "customer_id": customer_id},
        )
        row = result.mappings().first()
    return " | ".join(f"{key}: {value}" for key, value in row.items()) if row else None

async def create_refund_request(order_id: str, customer_id: str, reason: str) -> str | None:
    async with _session_factory()() as session:
        await session.execute(
            text(
                """
                INSERT INTO refund_requests (order_id, reason)
                SELECT o.id, :reason
                FROM orders AS o
                WHERE o.id = :order_id AND o.user_id = :customer_id
                ON CONFLICT (order_id) DO NOTHING;
                """
            ),
            {"reason": reason, "order_id": order_id, "customer_id": customer_id},
        )   
        await session.commit()
        result = await session.execute(
            text(
                """
                SELECT r.status
                FROM refund_requests AS r
                JOIN orders AS o ON o.id = r.order_id
                WHERE r.order_id = :order_id AND o.user_id = :customer_id
                """
            ),
            {"order_id": order_id, "customer_id": customer_id}
        )
    return result.scalar_one_or_none()