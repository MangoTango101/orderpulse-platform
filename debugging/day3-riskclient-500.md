# Root cause: POST /api/orders returned 500

## Symptom
Every valid order creation returned 500. Orders above the lab limit still
returned 422 correctly, because that path never calls the risk service.

## Reproduce
curl -i -X POST http://localhost:8080/api/orders \
  -H 'Content-Type: application/json' \
  -d '{"customerId":"C-1001","amount":1250}'

Expected 201. Actual 500.

## Isolate
- Risk service /health returned 200, so it was not down.
- The Java stack trace named RiskClient.score, narrowing the fault to the
  Java-to-Python hop.
- curl directly to POST /score with the same payload returned 200.
- Same endpoint, same body, different client. The fault was in how Java
  sent the request, not in the data or the Python service.

## Inspect
The risk service container log showed "Unsupported upgrade request"
immediately before each 422. Python's error body was
{"type":"missing","loc":["body"],"msg":"Field required"} - it had received
a request with no body at all.

## Root cause
Spring Boot 3.4's RestClient is backed by the JDK HttpClient, which attempts
an HTTP/2 upgrade by default. Uvicorn serves HTTP/1.1 only. The request body
was lost during the failed negotiation, so Python's validation error was
accurate.

## Fix
Pinned the client to HTTP_1_1 using JdkClientHttpRequestFactory, and moved
the correlation-ID header from a requestInterceptor to a requestInitializer.

## Verify
POST /api/orders returns 201 with a real riskScore. The risk service log
shows 200 OK with no upgrade warning.

## Prevention
The existing unit tests mock RiskClient, so the transport layer never runs
and cannot catch this class of defect. An integration test running Java
against a real risk-service container would.
