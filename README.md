# fastapi-clickhouse

> FastAPI webhook → ClickHouse, batched server-side via `async_insert`.

[![Python](https://img.shields.io/badge/python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Ruff](https://img.shields.io/badge/linting-ruff-261230?logo=ruff)](https://docs.astral.sh/ruff)
[![mypy](https://img.shields.io/badge/mypy-strict-2A6DB2)](https://mypy-lang.org)

---

## Architecture

```
FastAPI webhook → clickhouse-connect INSERT (async_insert=1, wait_for_async_insert=1)
                                              ↓
                                 ClickHouse MergeTree table analytics_events
```

`POST /webhook/analytics` inserts directly into ClickHouse on every request, with `async_insert=1` so ClickHouse itself buffers concurrent small inserts in memory and flushes them as one efficient write instead of creating a `MergeTree` part per request. `wait_for_async_insert=1` makes the call block until that flush is durably on disk, so the response only succeeds once the row is actually persisted — no application-side buffering needed.

This relies on requests arriving concurrently (FastAPI/uvicorn naturally serves many requests at once), which is exactly the scenario `async_insert` is designed for — per [Altinity's guidance](https://altinity.com/blog/using-async-inserts-for-peak-data-loading-rates-in-clickhouse), it's the recommended approach "where hundreds or thousands of agents send data continuously in small, real-time payloads." A message queue (Kafka, etc.) would instead be the right call if you need decoupling from ClickHouse downtime, replay, or fan-out to multiple consumers — none of which this foundation needs.

ClickHouse schema migrations live in `migrations/clickhouse/` (`{version}_{name}.sql`, multiple statements per file) and are applied by the `clickhouse_migrate` job via [clickhouse-migrations](https://github.com/zifter/clickhouse-migrations), which tracks applied versions so re-runs are no-ops.

## Stack

| Layer | Library |
|---|---|
| Web | [FastAPI](https://fastapi.tiangolo.com) |
| ClickHouse client | [clickhouse-connect](https://github.com/ClickHouse/clickhouse-connect) |
| ClickHouse migrations | [clickhouse-migrations](https://github.com/zifter/clickhouse-migrations) |
| Validation | [Pydantic v2](https://docs.pydantic.dev) |
| Config | [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings) |

## Getting started

```bash
just dc up -d --build
```

This starts `clickhouse` → `clickhouse_migrate` (applies `migrations/clickhouse/`) → `app`.

```bash
curl -X POST http://localhost:8000/webhook/analytics \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "event_type": "page_view", "ts": "2026-06-18T12:00:00+00:00"}'
```

Interactive docs at [`/docs`](http://localhost:8000/docs).

### Local development (without Docker)

```bash
uv sync --group dev
just dc up -d clickhouse
just run
```

## Development

```bash
just run          # start the dev server with hot reload
just lint         # ruff check + format check
just fmt          # ruff autofix + format
just typecheck    # mypy strict
```

Pre-commit hooks run ruff on every commit. Install once with:

```bash
uv run pre-commit install
```

<details>
<summary>Project structure</summary>

```
src/
├── main.py     # FastAPI app, lifespan (ClickHouse client), POST /webhook/analytics
├── config.py   # pydantic-settings
└── schemas.py  # AnalyticsEvent
migrations/
└── clickhouse/ # versioned SQL: plain MergeTree table
```

</details>

<details>
<summary>Configuration reference</summary>

| Variable | Default | Description |
|---|---|---|
| `MY_APP__CLICKHOUSE__HOST` | `localhost` | ClickHouse host |
| `MY_APP__CLICKHOUSE__PORT` | `9000` | ClickHouse native protocol port (used by migrations) |
| `MY_APP__CLICKHOUSE__HTTP_PORT` | `8123` | ClickHouse HTTP port (used by `clickhouse-connect`) |
| `MY_APP__CLICKHOUSE__USER` | `default` | ClickHouse user |
| `MY_APP__CLICKHOUSE__PASSWORD` | — | ClickHouse password (required, no default) |
| `MY_APP__CLICKHOUSE__DATABASE` | `default` | ClickHouse database |

</details>
