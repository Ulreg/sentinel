# SENTINEL MVP

Company-first pentest lead intelligence for Danish SMEs. Local-first development stack:
FastAPI + SQLAlchemy + PostgreSQL + Ollama + Next.js.

## Start locally

Requirements: Docker Desktop / Docker Engine with Compose.

```bash
cp .env.example .env
docker compose up -d --build
```

Services:
- API: http://localhost:8000
- API docs: http://localhost:8000/docs
- Dashboard: http://localhost:3000
- PostgreSQL: Intern Docker-service (db:5432)
- Ollama: Intern Docker-service (ollama:11434)

Pull a local model (in a second terminal):
```bash
docker compose exec ollama ollama pull gemma4:latest
```
Then set `OLLAMA_MODEL=gemma4:latest` in `.env` and restart the API:
```bash
docker compose up -d --force-recreate api
```

## AMD GPU (valgfrit)

På understøttede Linux-systemer med AMD GPU og ROCm:

```bash
docker compose -f docker-compose.yml -f docker-compose.amd.yml up -d

The API works without Ollama: website signals are still extracted with deterministic rules;
AI enrichment is marked unavailable until Ollama is reachable.

## MVP workflow

1. Add a company in the dashboard or `POST /companies`.
2. Run `POST /companies/{id}/research`.
3. Review observations and opportunities.
4. Open the company report.

Website research is passive HTTP retrieval of the supplied public website only. It does not
port-scan, authenticate, exploit, or test systems. Do not submit a site unless you have a
legitimate basis to research it. Respect robots.txt, site terms, rate limits and applicable law.

## API quick start

```bash
curl -X POST http://localhost:8000/companies \
  -H 'Content-Type: application/json' \
  -d '{"cvr_number":"12345678","company_name":"Eksempel ApS","website":"https://example.com","industry":"IT","employee_count":12,"city":"Holbaek"}'

curl -X POST http://localhost:8000/companies/1/research
curl http://localhost:8000/companies/1/report
```

## CVR connector status

The initial MVP includes a connector interface and a clearly marked placeholder. It does not
pretend to have live CVR access. Add an authorised Datafordeler/CVR credential and implement
the query in `backend/app/connectors/cvr.py` before enabling automated bulk discovery.

## Data and scoring

- Company Fit and Buying Intent are separate deterministic scores (0-100).
- Confidence is calculated from evidence quality and quantity.
- Each observation stores source URL, timestamp, classification and confidence.
- AI output is a hypothesis; it is never promoted to an observed fact automatically.
- No decision-maker, contact-person or personal-profile enrichment exists.

## Production hardening still required

Before production: authentication/authorization, migrations, secrets management, robust
robots.txt and domain rate limiting, legal review of data sources and retention, observability,
backups, connector-specific tests, and evaluation against manually labelled companies.
