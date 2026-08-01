# OrderPulse Platform

A two-service Java and Python learning project that follows a realistic path from local development to CI/CD, containers, Kubernetes, debugging, observability with Grafana and Splunk, progressive delivery, and an MCP server.

## Business scenario

A retail operations team accepts customer orders. The Java service stores orders in PostgreSQL. Before accepting an order, it calls a Python risk-scoring service. The Python service records scoring events in MongoDB. NGINX provides one entry point for local use. Kubernetes Ingress provides the cluster entry point.

## Services

- `java-order-service`: Spring Boot REST API, PostgreSQL, JUnit/MockMvc
- `python-risk-service`: FastAPI REST API, MongoDB, pytest
- `mcp-server`: Python MCP server exposing read-only order tools
- `gateway`: NGINX reverse proxy for local routing
- `infra`: Docker Compose, debug overlay, OpenTelemetry Collector, Prometheus, Tempo, Grafana, and Splunk overlay
- `k8s`: base deployment, HPA, blue-green, and canary examples
- `debugging`: Java, Python, container, and Kubernetes debugging drills

## Prerequisites

- Java 21 and Maven 3.9+
- Python 3.12+
- Git
- Docker Desktop with Docker Compose
- kubectl and either kind or minikube

## Quick start

```bash
cp .env.example .env
cd infra
docker compose --env-file ../.env up --build -d
curl http://localhost:8088/health
curl -X POST http://localhost:8088/api/orders \
  -H 'Content-Type: application/json' \
  -d '{"customerId":"C-1001","amount":1250.00}'
```

## Test locally without containers

```bash
cd java-order-service && mvn test
cd ../python-risk-service && python -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
pytest
```

## Debugging

Use `infra/docker-compose.debug.yml` to expose Java JDWP on port 5005 and Python debugpy on port 5678. Read `debugging/README.md` before starting. Never expose debug ports in production.

## Splunk logging lab

Use `infra/docker-compose.splunk.yml` to start a local Splunk instance. Create a HEC token in Splunk Web, then pipe Compose logs through `scripts/splunk_forwarder.py`. See `infra/splunk/README.md`.

## Repository workflow

Use short-lived branches:

```bash
git checkout -b feature/order-validation
# edit, test, commit, push, and open a pull request
git push -u origin feature/order-validation
```

Protect `main`, require pull requests, require CI checks, and squash merge.

## Notes

- The database manifests are suitable for a local lab. Use managed databases, persistent volumes, backups, encryption, and secret management for production.
- Replace `YOUR_DOCKERHUB_USER` in Kubernetes manifests.
- Docker Hub is a container image registry. JFrog Artifactory is a separate artifact-management product.
- The canary example requires ingress-nginx.

- Correlation IDs flow from Java to Python through `X-Correlation-ID` and appear in application logs for cross-service searches.

## Acceptance criteria

1. Create an order: POST /api/orders with a valid customerId and amount > 0
   returns 201 with id, status, riskScore, and createdAt.
2. Retrieve an order: GET /api/orders/{id} returns the same order after a
   service restart; an unknown id returns 404.
3. View a risk decision: an amount scoring >= 0.70 returns status REVIEW,
   and a matching document exists in MongoDB orderpulse.risk_events.

## Request path

Client -> NGINX gateway (:8088) -> Java order-service (:8080) -> Python
risk-service (:8000) -> MongoDB; order-service then writes to PostgreSQL
and returns the decision. X-Correlation-ID propagates across the Java-to-
Python hop and appears in both services' logs.
