package com.example.orderpulse.order;

import com.example.orderpulse.risk.RiskClient;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;
import java.util.UUID;

@Service
public class OrderService {
    private static final Logger log = LoggerFactory.getLogger(OrderService.class);
    private static final BigDecimal LAB_LIMIT = new BigDecimal("50000");

    private final OrderRepository repository;
    private final RiskClient riskClient;

    public OrderService(OrderRepository repository, RiskClient riskClient) {
        this.repository = repository;
        this.riskClient = riskClient;
    }

    public OrderResponse create(OrderRequest request) {
        if (request.amount().compareTo(LAB_LIMIT) > 0) {
            throw new OrderLimitExceededException(request.amount(), LAB_LIMIT);
        }

        var risk = riskClient.score(request.customerId(), request.amount());
        String status = risk.riskScore() >= 0.70 ? "REVIEW" : "ACCEPTED";
        var entity = new OrderEntity(UUID.randomUUID(), request.customerId(), request.amount(),
                status, risk.riskScore(), Instant.now());
        var saved = repository.save(entity);
        log.info("order_created orderId={} status={} riskScore={}", saved.getId(), saved.getStatus(), saved.getRiskScore());
        return OrderResponse.from(saved);
    }

    public OrderResponse get(UUID id) {
        return repository.findById(id)
                .map(OrderResponse::from)
                .orElseThrow(() -> new OrderNotFoundException(id));
    }

    public List<OrderResponse> list() {
        return repository.findAll().stream().map(OrderResponse::from).toList();
    }
}
