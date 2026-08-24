# FORGE: Autonomous Multi-Agent AI Software Engineering Platform

FORGE is an enterprise cost-conscious multi-agent system built using FastAPI, SQLAlchemy, Alembic, LangGraph, and PostgreSQL, designed to automate repository-level bug fixing, verification, security audits, and code reviews.

## Monorepo Layout
```
forge/
├── backend/            # FastAPI app router, configuration and database access
├── ai/                 # LangGraph definitions, agent nodes and state manager
├── frontend/           # Next.js control center
├── workers/            # Redis & SQS background worker orchestrators
├── code_intelligence/  # AST & Symbol Graph query engines (Tree-sitter)
├── sandbox/            # Secure Docker sandboxing policies and runner
├── memory/             # Repository scoped long-term memory schemas
├── evaluation/         # Benchmark suites and baseline test runner
├── infrastructure/     # Terraform configurations for AWS
├── tests/              # Pytest backend integrations and unit tests
├── docs/               # Technical designs and user guides
└── scripts/            # Deployment and utility scripts
```

## Tech Stack
- **Python 3.12+**
- **FastAPI**
- **LangGraph** (StateGraph multi-agent orchestration)
- **SQLAlchemy 2.0 + Alembic**
- **PostgreSQL**
- **Redis** (caching and pub/sub)
- **Celery / SQS** (asynchronous worker queues)
- **Tree-sitter** (symbol parsing)
- **Next.js & TypeScript** (frontend control center)
- **Terraform** (AWS S3, RDS, ECS, SQS)
- **OpenTelemetry** (observability)

## Quick Start
1. Copy environmental template:
   ```bash
   cp .env.example .env
   ```
2. Start the local stack using Docker Compose:
   ```bash
   docker compose up -d
   ```
3. Run test suites locally:
   ```bash
   pytest
   ```
