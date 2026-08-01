package com.example.orderpulse.order;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

public record OrderResponse(
        UUID id,
        String customerId,
        BigDecimal amount,
        String status,
        double riskScore,
        Instant createdAt
) {
    static OrderResponse from(OrderEntity entity) {
        return new OrderResponse(entity.getId(), entity.getCustomerId(), entity.getAmount(),
                entity.getStatus(), entity.getRiskScore(), entity.getCreatedAt());
    }
}
