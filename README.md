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
# protection test

## Observability

Run the stack with the observability overlay to enable distributed tracing:

```bash
cd infra
docker compose --env-file ../.env \
  -f docker-compose.yml -f docker-compose.dev.yml -f docker-compose.observability.yml \
  up --build -d
```

This attaches the OpenTelemetry Java agent to order-service and wraps
risk-service in `opentelemetry-instrument`. Neither service's source code
changes. Telemetry flows to an OTel Collector, which fans traces out to Tempo
and metrics to Prometheus, both readable in Grafana at http://localhost:3000.

The Java agent must be downloaded first; it is not in the repository:

```bash
curl -L -o tools/opentelemetry-javaagent.jar \
  https://github.com/open-telemetry/opentelemetry-java-instrumentation/releases/latest/download/opentelemetry-javaagent.jar
```

A single trace spans both services, showing where a request spent its time:
gateway, Java handling, the outbound call to Python, and the Mongo write.

Useful Prometheus queries. Note the label is `exported_job`, not
`service_name` - the collector's Prometheus exporter renames it:
Correlation IDs propagate as `X-Correlation-ID` from the client through NGINX,
Java, and Python, so one identifier ties together every log line for a request.

**Not completed:** Splunk log search. `splunk/splunk` publishes no arm64
manifest, so it cannot run on Apple Silicon. The Grafana dashboard panels and
the Day 13 blue-green and canary exercises were also not completed. Tracing
and metrics collection do work.

## Rollback

**Kubernetes** - a Deployment keeps its previous ReplicaSet, so a bad release
can be reverted without rebuilding:

```bash
kubectl -n orderpulse rollout undo deployment/order-service
kubectl -n orderpulse rollout status deployment/order-service
```

A rolling update will not terminate healthy old pods until replacements pass
their readiness probe. A bad image tag therefore stalls the rollout rather
than taking the service down; the old pods keep serving while the new pod sits
in ImagePullBackOff.

To pin a specific known-good build instead of stepping back one revision:

```bash
kubectl -n orderpulse set image deployment/order-service \
  order-service=mangotango101/orderpulse-order:<tag>
```

This is why images are tagged with a semantic version and a commit SHA rather
than `latest`. A mutable tag gives you nothing to roll back to.

**Compose** - rebuild from the previous commit, or point
`infra/docker-compose.hub.yml` at an earlier published tag and bring the stack
up with `--no-build`.

**Database changes are not covered by either.** Schema is managed by JPA
`ddl-auto: update`, which is unsuitable for production. A real deployment needs
versioned, reversible migrations (Flyway or Liquibase), and a rollback plan
that accounts for data written under the new schema.
