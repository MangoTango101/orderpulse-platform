-- Day 3: OrderPulse SQL exercises

-- Most recent orders
SELECT id, customer_id, amount, status, risk_score, created_at
FROM orders
ORDER BY created_at DESC
LIMIT 10;

-- Count of orders by status
SELECT status, COUNT(*) FROM orders GROUP BY status;

-- Average amount of accepted orders
SELECT AVG(amount) AS average_amount FROM orders WHERE status = 'ACCEPTED';

-- Orders the risk service flagged as high risk
SELECT customer_id, amount, risk_score
FROM orders
WHERE risk_score >= 0.70
ORDER BY risk_score DESC;

-- Index candidate: supports lookups of one customer's order history.
-- Measured on 20,000 seeded rows: Seq Scan before, Index Scan after.
-- An index costs disk space and slows writes, so verify with EXPLAIN
-- before adding one in production.
CREATE INDEX idx_orders_customer_id ON orders (customer_id);
