# OrderPulse debugging lab

Use tests first, then a debugger when you need to inspect state or execution flow.
Do not expose debug ports in production.

## Debugging workflow

1. Reproduce the defect with one small request.
2. Record the expected and actual result.
3. Narrow the failing layer: gateway, Java, Python, PostgreSQL, MongoDB, or network.
4. Check logs, health endpoints, configuration, and recent changes.
5. Write or identify a failing test.
6. Attach the debugger and stop at the smallest relevant boundary.
7. Inspect inputs, local variables, exceptions, thread state, and downstream response.
8. Fix the cause, rerun the failing test, then run the full suite.
9. Remove temporary breakpoints and unsafe debug logging.

## Java remote debugging

Start the base stack with the debug overlay:

```bash
cd infra
docker compose --env-file ../.env \
  -f docker-compose.yml -f docker-compose.debug.yml up --build order-service
```

Attach a Java debugger to `localhost:5005`. Useful breakpoints:

- `OrderController.create`
- `OrderService.create`
- `RiskClient.score`
- `ApiExceptionHandler`

Inspect the request amount, risk response, chosen status, and saved entity.

## Python remote debugging

The debug image waits for a debugger on `localhost:5678` before Uvicorn starts.
Attach a Python debugger, then place breakpoints in:

- `app.main.score_order`
- `app.risk.calculate_risk`
- `app.database.record_event`

After attachment, send a `/score` request and inspect validation, score boundaries,
and MongoDB write behavior.

## Command-line diagnosis

```bash
curl -v http://localhost:8088/health
docker compose -f infra/docker-compose.yml ps
docker compose -f infra/docker-compose.yml logs --tail=100 order-service risk-service gateway
docker inspect orderpulse-order-service-1
```

```bash
kubectl -n orderpulse get pods,svc,endpoints,ingress
kubectl -n orderpulse describe pod POD_NAME
kubectl -n orderpulse logs POD_NAME --previous
kubectl -n orderpulse exec deploy/order-service -- printenv | sort
kubectl -n orderpulse port-forward svc/order-service 8080:8080
```

## Guided defect drills

- Set `RISK_SERVICE_URL` to a bad hostname and trace the resulting Java failure.
- Send amount `0` and follow validation from HTTP response to exception handler.
- Stop MongoDB and observe Python behavior, logs, and API response.
- Use a bad container tag to create `ImagePullBackOff` and diagnose events.
- Set an incorrect PostgreSQL password and distinguish readiness from connectivity.

For each drill, save: symptom, reproduction command, failing layer, evidence, root
cause, fix, regression test, and cleanup step.
