import logging
from uuid import uuid4

from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from .database import record_event
from .risk import calculate_risk, risk_level

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s level=%(levelname)s service=risk-service %(message)s",
)
logger = logging.getLogger("orderpulse.risk")
app = FastAPI(title="OrderPulse Risk Service", version="0.1.0")


class RiskRequest(BaseModel):
    customerId: str = Field(min_length=1)
    amount: float = Field(gt=0)


class RiskResponse(BaseModel):
    riskScore: float
    riskLevel: str


@app.middleware("http")
async def add_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-ID") or str(uuid4())
    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = correlation_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/score", response_model=RiskResponse)
def score_order(request: RiskRequest, http_request: Request) -> RiskResponse:
    score = calculate_risk(request.customerId, request.amount)
    level = risk_level(score)
    record_event(request.customerId, request.amount, score, level)
    logger.info(
        "risk_scored correlationId=%s riskLevel=%s riskScore=%.2f",
        http_request.state.correlation_id,
        level,
        score,
    )
    return RiskResponse(riskScore=score, riskLevel=level)
