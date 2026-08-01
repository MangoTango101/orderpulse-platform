package com.example.orderpulse.order;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.UUID;

@Entity
@Table(name = "orders")
public class OrderEntity {
    @Id
    private UUID id;
    private String customerId;
    private BigDecimal amount;
    private String status;
    private double riskScore;
    private Instant createdAt;

    protected OrderEntity() {}

    public OrderEntity(UUID id, String customerId, BigDecimal amount, String status,
                       double riskScore, Instant createdAt) {
        this.id = id;
        this.customerId = customerId;
        this.amount = amount;
        this.status = status;
        this.riskScore = riskScore;
        this.createdAt = createdAt;
    }

    public UUID getId() { return id; }
    public String getCustomerId() { return customerId; }
    public BigDecimal getAmount() { return amount; }
    public String getStatus() { return status; }
    public double getRiskScore() { return riskScore; }
    public Instant getCreatedAt() { return createdAt; }
}
