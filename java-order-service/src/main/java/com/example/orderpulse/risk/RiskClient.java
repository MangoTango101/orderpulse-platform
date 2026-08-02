package com.example.orderpulse.risk;

import com.example.orderpulse.CorrelationIdFilter;
import org.slf4j.MDC;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import java.math.BigDecimal;
import java.net.http.HttpClient;

@Component
public class RiskClient {
    private final RestClient restClient;

    public RiskClient(RestClient.Builder builder, @Value("${risk.service.url}") String baseUrl) {
        HttpClient httpClient = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .build();

        this.restClient = builder
                .baseUrl(baseUrl)
                .requestFactory(new JdkClientHttpRequestFactory(httpClient))
                .requestInitializer(request -> {
                    String correlationId = MDC.get(CorrelationIdFilter.MDC_KEY);
                    if (correlationId != null) {
                        request.getHeaders().set(CorrelationIdFilter.HEADER, correlationId);
                    }
                })
                .build();
    }

    public RiskResponse score(String customerId, BigDecimal amount) {
        RiskResponse response = restClient.post()
                .uri("/score")
                .body(new RiskRequest(customerId, amount))
                .retrieve()
                .body(RiskResponse.class);
        if (response == null) {
            throw new IllegalStateException("Risk service returned an empty response");
        }
        return response;
    }

    public record RiskRequest(String customerId, BigDecimal amount) {}
    public record RiskResponse(double riskScore, String riskLevel) {}
}
