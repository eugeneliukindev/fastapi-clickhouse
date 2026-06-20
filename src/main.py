from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import clickhouse_connect
from fastapi import FastAPI

from src.config import settings
from src.schemas import AnalyticsEvent


@asynccontextmanager
async def lifespan(app_: FastAPI) -> AsyncGenerator[None]:
    clickhouse_client = await clickhouse_connect.get_async_client(
        host=settings.clickhouse.host,
        port=settings.clickhouse.http_port,
        username=settings.clickhouse.user,
        password=settings.clickhouse.password.get_secret_value(),
        database=settings.clickhouse.database,
    )
    app_.state.clickhouse_client = clickhouse_client

    yield

    await clickhouse_client.close()


app = FastAPI(lifespan=lifespan)


@app.post("/webhook/analytics")
async def receive_analytics_event(payload: AnalyticsEvent) -> dict[str, str]:
    """ClickHouse batches small concurrent inserts itself (async_insert) and only
    acknowledges once the data is durably flushed (wait_for_async_insert), so this stays safe
    without any application-side buffering — at the cost of coupling this request's latency
    and availability to ClickHouse.
    """
    await app.state.clickhouse_client.insert(
        "analytics_events",
        data=[[payload.user_id, payload.event_type, payload.ts]],
        column_names=["user_id", "event_type", "ts"],
        settings={
            "async_insert": 1,
            "wait_for_async_insert": 1,
        },
    )
    return {"status": "accepted"}
