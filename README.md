# AI Service Reliability Monitoring

An observable AI-powered backend built with FastAPI. Users ask sales questions in plain English via `POST /ask`; a mock AI workflow picks the right business action, calculates the answer from mock sales data, and replies in natural language. Every request is traceable through **request correlation IDs**, **structured JSON logs**, and **Prometheus metrics**.

## Architecture

```
Client → [Middleware: request ID · latency · logs · metrics]
       → [Pydantic validation]            (bad input → 422)
       → [AI workflow: ai_service]        (unsupported → 400)
       → [Business logic: sales_service]  (data outage → 503)
       → JSON response with request_id
```

## How to run

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000 --no-access-log
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/ask` | Ask a sales question |
| GET | `/health` | Liveness check |
| GET | `/metrics` | Prometheus metrics |

Supported questions: *"Generate a sales report"*, *"What are the total sales?"*, *"Which product generated the highest revenue?"*

```bash
curl -s -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -H "X-Request-ID: demo-001" \
  -d '{"question": "What are the total sales?"}'
```
```json
{"request_id": "demo-001", "status": "success", "response": "Total sales were $35,850.00."}
```

## Observability

**Structured JSON logs:** every line includes `timestamp`, `level`, `event`, `request_id`, plus context such as `method`, `endpoint`, `status_code`, `latency_ms`. User questions are never logged; only their length is.

**Prometheus metrics** (`/metrics`):
| Metric | Type | Labels |
|---|---|---|
| `http_requests_total` | Counter | method, endpoint, status_code, outcome (success/failure) |
| `http_request_duration_seconds` | Histogram | method, endpoint |
| `ai_requests_total` | Counter | intent |

Endpoint labels use route templates (unknown paths become `unmatched`) to keep metric cardinality low.

## Engineering improvement: request correlation IDs

- The middleware reads a valid `X-Request-ID` header or generates a UUID.
- The ID is stored in a `ContextVar`, so any code can read it safely even with concurrent requests.
- It appears in the **response header**, the **response body** (success and error), and **every log line**.
- Incoming IDs are validated (letters, digits, `. _ -`, max 64 chars) to prevent log injection.

**Why:** when a user reports a failure, one ID finds every log line for that request: `grep <request-id> server.log`.

Note: correlation IDs link events **within this service**; they are not distributed tracing.

## Error handling

| Case | Status | `error.type` |
|---|---|---|
| Empty or invalid question | 422 | `validation_error` |
| Unsupported question | 400 | `unsupported_question` |
| Sales data unavailable | 503 | `service_unavailable` |
| Unexpected error | 500 | `internal_error` |

Errors never expose stack traces or echo user input.

## Debugging demo (simulated outage)

```bash
SIMULATE_SALES_OUTAGE=true uvicorn app.main:app --port 8000 --no-access-log 2>&1 | tee server.log
curl -s -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
  -H "X-Request-ID: demo-outage-001" -d '{"question": "What are the total sales?"}'
grep demo-outage-001 server.log
```

## Tests

```bash
pytest -v
```
Covers: health, success with request ID, 422 validation, 400 unsupported question, 503 outage, metrics.

## Limitations

- Mock AI (keyword rules), not a real LLM
- Mock in-memory sales data
- Metrics reset on restart (Prometheus server not included)
- No distributed tracing, authentication or rate limiting
- Dependency versions use `>=`, not pinned