# Root cause: orders scoring exactly 0.70 were accepted instead of reviewed

## Symptom
No error, no crash, no log entry. An order whose risk score landed exactly
on 0.70 was assigned ACCEPTED rather than REVIEW, so a high-risk order
skipped manual review silently.

## Reproduce
Unit test: OrderServiceTest.scoreExactlyAtThresholdGoesToReview
Stub the risk client to return exactly 0.70 and assert the resulting status.

    Expected: REVIEW
    Actual:   ACCEPTED

## Isolate
The failure was confined to OrderServiceTest. The controller tests, the
not-found test, and the lab-limit test all still passed, which placed the
fault inside the status decision in OrderService rather than in routing,
validation, or persistence.

## Inspect
OrderService.create line 31:

    String status = risk.riskScore() > 0.70 ? "REVIEW" : "ACCEPTED";

The Python service classifies HIGH as score >= 0.70 (app/risk.py). Java was
using a strictly-greater comparison, so the two services disagreed about
the single value 0.70.

## Root cause
An off-by-one-comparison error. The boundary is inclusive on the Python
side and was exclusive on the Java side. Exactly one input value behaves
differently, which is why nothing crashed and no log line appeared.

## Fix
Restored the inclusive comparison:

    String status = risk.riskScore() >= 0.70 ? "REVIEW" : "ACCEPTED";

## Verify
mvn clean test: 9 tests, 0 failures, run twice from a clean state.

## Prevention
- OrderServiceTest.scoreExactlyAtThresholdGoesToReview pins the Java side.
- test_risk.py::test_risk_level_boundaries pins the Python side with
  parametrized cases at 0.399/0.40 and 0.699/0.70.
- The threshold is duplicated across two services in two languages. A
  shared contract test, or moving the threshold into configuration read by
  both, would remove the possibility of them drifting apart.

## Note on observability
The Java log line formats the score with %.2f, so a score of 0.799 is
logged as 0.80. Log values cannot be matched exactly against API values.
Relevant to Day 12 field extraction.
