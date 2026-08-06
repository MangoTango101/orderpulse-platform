# Day 6 test matrix

## Java (9 tests)

| Test | Layer | Scenario | Expected |
|---|---|---|---|
| lowRiskOrderIsAccepted | unit | score 0.12 | status ACCEPTED |
| highRiskOrderGoesToReview | unit | score 0.82 | status REVIEW |
| scoreExactlyAtThresholdGoesToReview | unit | score exactly 0.70 | status REVIEW |
| amountAboveLabLimitIsRejected | unit | amount 50000.01 | throws; risk client and repository untouched |
| unknownOrderThrowsNotFound | unit | id not in repository | OrderNotFoundException |
| invalidAmountReturns400 | API | amount 0 | 400 and error body |
| aboveLabLimitReturns422 | API | service throws limit exception | 422 and error body |
| unknownOrderReturns404 | API | service throws not found | 404 and error body |
| createReturns201 | API | valid request | 201 and populated body |

## Python (18 tests)

| Test | Layer | Scenario | Expected |
|---|---|---|---|
| test_risk_level_boundaries | unit | 6 parametrized cases | LOW below 0.40, MEDIUM to 0.699, HIGH from 0.70 |
| test_calculate_risk_is_deterministic | unit | same input twice | identical score |
| test_calculate_risk_increases_with_amount | unit | 12000 vs 500 | higher amount scores higher |
| test_calculate_risk_is_capped | unit | very large amount | score <= 0.99 |
| test_different_customers_score_differently | unit | same amount, different customer | different scores |
| test_record_event_includes_model_version | unit | monkeypatched insert | document carries modelVersion |
| test_score_rejects_zero_amount | API | amount 0 | 422 |
| test_score_rejects_missing_amount | API | no amount field | 422 |
| test_score_rejects_empty_customer_id | API | empty customerId | 422 |
| test_score_returns_same_body_twice | API | same payload twice | identical response body |
| test_score_echoes_correlation_id | API | X-Correlation-ID header | echoed in response headers |

## Integration test plan (not yet implemented)

The unit tests mock RiskClient, so the Java-to-Python transport never runs.
That is exactly the gap that let the HTTP/2 body-drop defect through
(see debugging/day3-riskclient-500.md).

Planned coverage using real containers:

1. Start postgres, mongo, and risk-service via Testcontainers or the
   Compose stack.
2. POST a valid order to the real Java service and assert 201 with a
   populated riskScore, proving the transport works end to end.
3. Assert the order row exists in PostgreSQL after the call.
4. Assert the audit document exists in MongoDB with modelVersion set.
5. Assert a supplied X-Correlation-ID appears in both services' logs.
6. Stop the risk service and assert order creation fails cleanly rather
   than hanging, confirming a bounded timeout.

Kept as an extension because it needs container startup in CI, which
lengthens the pipeline considerably.
