package com.example.orderpulse.order;

import java.math.BigDecimal;

public class OrderLimitExceededException extends RuntimeException {
    public OrderLimitExceededException(BigDecimal amount, BigDecimal limit) {
        super("Order amount " + amount + " exceeds the lab limit of " + limit);
    }
}
