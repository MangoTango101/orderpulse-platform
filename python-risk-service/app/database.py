import os
from datetime import UTC, datetime

from pymongo import MongoClient
from pymongo.errors import PyMongoError

MODEL_VERSION = "lab-v1"

_MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
_client = MongoClient(_MONGO_URL, serverSelectionTimeoutMS=500)
_collection = _client["orderpulse"]["risk_events"]


def record_event(customer_id: str, amount: float, score: float, level: str) -> None:
    try:
        _collection.insert_one({
            "customerId": customer_id,
            "amount": amount,
            "riskScore": score,
            "riskLevel": level,
            "modelVersion": MODEL_VERSION,
            "createdAt": datetime.now(UTC),
        })
    except PyMongoError:
        # The lab API remains available when MongoDB is temporarily unavailable.
        # A production service should emit a metric and use a retry or queue.
        return
