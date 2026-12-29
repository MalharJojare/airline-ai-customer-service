# Architecture and extension points

## Service boundaries

- `frontend`: React/TypeScript single-page application, served by Nginx.
- `backend`: FastAPI REST API, OpenAI orchestration, and airline tool adapters.
- `db`: PostgreSQL persistence for conversations, messages, and demo service requests.

## Request flow

1. Browser sends a chat message to `POST /api/chat`.
2. API persists the user message.
3. Backend loads recent conversation messages and sends them to OpenAI.
4. The model can request one of the explicitly registered tools.
5. Backend executes the local demo adapter and returns the tool result to the model.
6. Assistant response is persisted and returned to the browser.

## Replacing demo adapters

Replace functions in `backend/app/airline_tools.py` with adapters to airline-owned systems. Keep credentials server-side, scope each integration to the minimum required permissions, validate inputs, and add timeouts/retries/idempotency. Do not let the model directly call arbitrary URLs or SQL.

## Suggested next increments

1. Authentication and customer identity verification.
2. Alembic migrations and structured audit events.
3. Airline policy retrieval (approved documents, metadata, versioning, citations).
4. Read-only PNR/flight integrations.
5. Human-approved workflows for irreversible actions.
6. Automated conversation evaluations and adversarial tests.
7. Metrics/tracing, dashboards, alerting, and deployment to a managed container platform.
