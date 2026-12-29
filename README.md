# Airline AI Customer Service Platform

A Docker-first demo platform for an airline customer-service assistant. The React UI, FastAPI service, and PostgreSQL database run as separate containers and are orchestrated together with Docker Compose.

## Features

- AI customer-service chat powered by OpenAI (bring your own API key).
- Tool calling for demo booking lookup, flight status, policy lookup, and service-request creation.
- Persistent conversations and messages in PostgreSQL.
- Responsive chat UI with conversation history.
- API health/readiness endpoints and OpenAPI docs.
- Backend tests, frontend lint/build checks, GitHub Actions CI, and Jenkins pipeline.
- Demo airline data only. No live airline reservation, payment, ticketing, or identity systems are connected.

## Architecture


```text
Browser
  |
  v
Nginx (React static frontend, port 8080)
  | /api/*
  v
FastAPI (port 8000)
  |                 \
  v                  v
PostgreSQL         OpenAI API
```

## Prerequisites

- Docker Desktop (Windows/macOS) or Docker Engine + Compose plugin (Linux)
- An OpenAI API key
- Git (optional, for CI/CD)

## Run locally

1. Extract the ZIP and open a terminal in the project directory.
2. Copy the environment template:

   **PowerShell**
   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS/Linux**
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` and set `OPENAI_API_KEY`. The app can start without a key, but AI replies will return a helpful configuration error.
4. Start everything:

   ```bash
   docker compose up --build -d
   ```

5. Open:
   - Frontend: http://localhost:8080
   - API documentation: http://localhost:8000/docs
   - API health: http://localhost:8000/health

6. Follow logs:
   ```bash
   docker compose logs -f
   ```

7. Stop:
   ```bash
   docker compose down
   ```

To remove containers **and database data**:
```bash
docker compose down -v
```

## First conversation

Try:
- "What is the baggage allowance?"
- "Can you check booking AB123456?"
- "What's the status of flight FL100?"
- "I need help with a refund."

Demo booking references: `AB123456`, `CD789012`.  
Demo flight numbers: `FL100`, `FL205`.

The assistant clearly identifies the demo data and does not perform a real booking change or cancellation. It can create a support request in the local demo database.

## Configuration

See `.env.example`.

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `OPENAI_MODEL` | Model name; default `gpt-4o-mini` |
| `DATABASE_URL` | PostgreSQL connection string used inside Docker |
| `CORS_ORIGINS` | Allowed browser origins |
| `APP_ENV` | `development` or `production` |

Do not commit `.env`. Keep API keys in Jenkins Credentials or your CI provider's secret store.

## Run tests

Backend:
```bash
docker compose run --rm backend pytest -q
```

Frontend lint/build:
```bash
docker compose run --rm frontend-build
```

The frontend build helper is defined in `docker-compose.yml`; alternatively:
```bash
cd frontend
npm ci
npm run lint
npm run build
```

## Jenkins

Jenkins is provided as an optional Compose overlay. Start the app first, then run:

```bash
docker compose -f docker-compose.yml -f docker-compose.jenkins.yml up -d jenkins
```

Open http://localhost:8090. Get the initial password:
```bash
docker compose -f docker-compose.yml -f docker-compose.jenkins.yml exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Install suggested plugins during setup, including **Pipeline** and **Git** if prompted. Create a Pipeline job pointing to your Git repository and select **Pipeline script from SCM** (Jenkinsfile at repository root).

The Jenkins container uses the host Docker socket so its pipeline can build/test images. This grants Jenkins substantial control over the Docker host; use only in a trusted local development environment. For production, use an isolated build agent and managed secrets.

## CI/CD

- `.github/workflows/ci.yml`: GitHub Actions checks backend tests and frontend lint/build on pushes and pull requests.
- `Jenkinsfile`: Jenkins pipeline performs checkout, backend tests, frontend checks, image build, and optional deployment.
- Add `OPENAI_API_KEY` to your deployment environment; tests do not require it.

For a first Jenkins run, the pipeline builds the application images and runs tests. To deploy from Jenkins, configure a trusted deployment agent and set `DEPLOY_ENABLED=true` as a Jenkins environment variable. Do not expose a public Docker socket.

## API overview

- `GET /health` – liveness
- `GET /ready` – database readiness
- `GET /api/conversations` – list recent conversations
- `POST /api/conversations` – create a conversation
- `GET /api/conversations/{id}/messages` – conversation history
- `POST /api/chat` – send a message and receive an AI response

Interactive API docs: `/docs`.

## Important production-readiness work

This is a runnable starter, not a production airline deployment. Before real customer use, add:
- Airline-approved policy content and retrieval with versioning/citations.
- Authentication, authorization, rate limiting, abuse prevention, and audit controls.
- PII minimization, encryption/key management, retention policies, and privacy/legal review.
- Real airline integrations behind authenticated, least-privilege service adapters.
- Human approval for refunds, cancellations, rebooking, payments, and other irreversible actions.
- Observability, evaluation datasets, red-team testing, incident response, backups, and load testing.
- A proper migration workflow (Alembic) and production secrets management.

Never put passenger PII or real booking credentials into this demo.
