package com.example.orderpulse.order;

import com.example.orderpulse.risk.RiskClient;
import org.junit.jupiter.api.Test;
import java.math.BigDecimal;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class OrderServiceTest {
    @Test
    void highRiskOrderGoesToReview() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        when(riskClient.score("C-1", new BigDecimal("9000")))
                .thenReturn(new RiskClient.RiskResponse(0.82, "HIGH"));
        when(repository.save(any(OrderEntity.class))).thenAnswer(invocation -> invocation.getArgument(0));

        OrderService service = new OrderService(repository, riskClient);
        OrderResponse response = service.create(new OrderRequest("C-1", new BigDecimal("9000")));

        assertEquals("REVIEW", response.status());
        assertEquals(0.82, response.riskScore(), 0.001);
    }
}
