package com.example.orderpulse.order;

import com.example.orderpulse.risk.RiskClient;
import org.junit.jupiter.api.Test;
import java.math.BigDecimal;
import java.util.Optional;
import java.util.UUID;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

class OrderServiceTest {

    private OrderService serviceWithScore(OrderRepository repository, RiskClient riskClient,
                                          BigDecimal amount, double score, String level) {
        when(riskClient.score("C-1", amount)).thenReturn(new RiskClient.RiskResponse(score, level));
        when(repository.save(any(OrderEntity.class))).thenAnswer(i -> i.getArgument(0));
        return new OrderService(repository, riskClient);
    }

    @Test
    void lowRiskOrderIsAccepted() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        OrderService service = serviceWithScore(repository, riskClient, new BigDecimal("500"), 0.12, "LOW");

        OrderResponse response = service.create(new OrderRequest("C-1", new BigDecimal("500")));

        assertEquals("ACCEPTED", response.status());
        assertEquals(0.12, response.riskScore(), 0.001);
    }

    @Test
    void highRiskOrderGoesToReview() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        OrderService service = serviceWithScore(repository, riskClient, new BigDecimal("9000"), 0.82, "HIGH");

        OrderResponse response = service.create(new OrderRequest("C-1", new BigDecimal("9000")));

        assertEquals("REVIEW", response.status());
    }

    @Test
    void scoreExactlyAtThresholdGoesToReview() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        OrderService service = serviceWithScore(repository, riskClient, new BigDecimal("7000"), 0.70, "HIGH");

        OrderResponse response = service.create(new OrderRequest("C-1", new BigDecimal("7000")));

        assertEquals("REVIEW", response.status(), "0.70 is inclusive: >= not >");
    }

    @Test
    void amountAboveLabLimitIsRejected() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        OrderService service = new OrderService(repository, riskClient);

        assertThrows(OrderLimitExceededException.class,
                () -> service.create(new OrderRequest("C-1", new BigDecimal("50000.01"))));

        verifyNoInteractions(riskClient, repository);
    }

    @Test
    void unknownOrderThrowsNotFound() {
        OrderRepository repository = mock(OrderRepository.class);
        RiskClient riskClient = mock(RiskClient.class);
        UUID id = UUID.randomUUID();
        when(repository.findById(id)).thenReturn(Optional.empty());

        OrderService service = new OrderService(repository, riskClient);

        assertThrows(OrderNotFoundException.class, () -> service.get(id));
    }
}
