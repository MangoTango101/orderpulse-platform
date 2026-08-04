# Day 5: End-to-end request flow

## Path of POST /api/orders

1. Client sends the request to localhost:8088 (NGINX gateway).
2. NGINX matches the /api/orders location, stamps X-Request-Id, and proxies
   to order-service:8080 over the internal Docker network.
3. Java validates the payload, then applies the lab-limit rule before any
   downstream call.
4. Java calls risk-service:8000 POST /score, forwarding X-Correlation-ID.
5. Python scores the order deterministically and writes an audit document
   to MongoDB (orderpulse.risk_events).
6. Python returns riskScore and riskLevel.
7. Java assigns ACCEPTED or REVIEW at the 0.70 threshold, writes the order
   row to PostgreSQL, and returns 201.
8. The response travels back through NGINX to the client.

Only the gateway is published to the host. order-service is reachable
only inside the Docker network, so clients cannot bypass the gateway.

## Gateway routing

| Path | Destination | Note |
|---|---|---|
| /health | NGINX itself | Returns component=gateway |
| /api/orders | order-service:8080 | Path passed through unchanged |
| /api/risk/ | risk-service:8000 | Prefix stripped by rewrite |

## Traffic layers

Client -> CDN -> load balancer -> API gateway -> service -> pod

- CDN (Akamai): caches static assets and safe public GET responses at the edge.
- Load balancer: distributes traffic across healthy instances. Day 11.
- API gateway (NGINX here): path routing, request ids, and later auth and
  rate limiting.
- Web server: NGINX also fills this role in the lab.

### Cache rules

Cacheable: static assets, public GET responses identical for every caller.
Never cacheable: all POST requests, and any GET returning one customer's
data. Caching POST /api/orders would return a stale order instead of
creating one. Caching GET /api/orders/{id} risks serving one customer's
order to another.

## Resilience

- Timeout: the Java to Python call needs a bounded timeout so a slow risk
  service cannot exhaust the order service's threads.
- Retry: safe for reads. NOT safe for order creation as written. A timeout
  cannot distinguish "the call failed" from "the call succeeded and the
  response was lost", so a blind retry can create a duplicate order.
  Safe retries require an idempotency key supplied by the client and
  deduplicated server-side.
- Circuit breaker: after repeated failures, stop calling the risk service
  for a cooldown period and fail fast instead of queueing requests.

## Correlation

X-Correlation-ID propagates from the client through NGINX, Java, and Python.
Verified: DEMO-67890 appears in both order-service and risk-service logs
for a single request.

Known gap: the two services emit different log formats. Java uses an ISO
timestamp with a logger field; Python uses a comma-separated millisecond
timestamp with no logger. Grep works today, but Splunk field extraction on
Day 12 will need this normalised.

## Data formats

| Format | Used for | Rule |
|---|---|---|
| JSON | HTTP request and response bodies | Programmatic source of truth |
| YAML | Compose, Kubernetes, CI, app config | Lint it; indentation is significant |
| TOON | Optional compact form for uniform AI-bound data | Convert from JSON and validate |

TOON declares field names once in a header and lists values per row, so
uniform records avoid repeating keys. JSON repeats every key on every
record.
