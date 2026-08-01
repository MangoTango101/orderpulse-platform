# Splunk local logging lab

This overlay starts a single Splunk Enterprise instance for development practice.
It is not a production topology.

## 1. Start Splunk

```bash
cd infra
docker compose --env-file ../.env \
  -f docker-compose.yml \
  -f docker-compose.splunk.yml up -d splunk
```

Open `http://localhost:8000` and sign in with `admin` plus the value of
`SPLUNK_PASSWORD` from `.env`. Initial startup can take several minutes.

## 2. Create an HTTP Event Collector token

In Splunk Web, open **Settings -> Data Inputs -> HTTP Event Collector**.
Create a token named `orderpulse-local`, use the `main` index, and copy the token
into `.env` as `SPLUNK_HEC_TOKEN`. Keep HEC on port 8088.

## 3. Verify HEC

```bash
set -a; source ../.env; set +a
curl -k https://localhost:8088/services/collector/event \
  -H "Authorization: Splunk $SPLUNK_HEC_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"event":"orderpulse HEC check","sourcetype":"orderpulse:manual"}'
```

A successful response contains `"code":0`.

## 4. Forward application logs

Start the application stack, then run this from the repository root:

```bash
set -a; source .env; set +a
docker compose --env-file .env -f infra/docker-compose.yml logs -f --no-color \
  order-service risk-service gateway | python scripts/splunk_forwarder.py
```

Generate orders in another terminal. Search Splunk with:

```spl
index=main sourcetype="orderpulse:compose"
| stats count by service
```

```spl
index=main sourcetype="orderpulse:compose" (ERROR OR Exception OR "status=REVIEW")
| table _time service event
```

```spl
index=main sourcetype="orderpulse:compose" correlationId=*
| transaction correlationId
| table _time correlationId service duration eventcount
```

## Production note

Use a supported collection path with buffering, retries, TLS verification,
secret management, index design, retention controls, and access restrictions.
Never place a HEC token in source control.
