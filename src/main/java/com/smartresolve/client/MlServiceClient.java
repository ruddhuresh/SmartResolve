package com.smartresolve.client;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

import java.time.Duration;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

@Component
public class MlServiceClient {

    private static final Logger log = LoggerFactory.getLogger(MlServiceClient.class);

    private static final Set<String> ALLOWED_CATEGORIES = Set.of(
            "Billing", "Technical", "Delivery", "Product Quality", "Customer Service");

    private final RestClient restClient;
    private final double minConfidence;

    public MlServiceClient(@Value("${ml.service.url}") String baseUrl,
                           @Value("${ml.service.timeout-ms}") int timeoutMs,
                           @Value("${ml.service.min-confidence}") double minConfidence) {
        SimpleClientHttpRequestFactory requestFactory = new SimpleClientHttpRequestFactory();
        requestFactory.setConnectTimeout(Duration.ofMillis(timeoutMs));
        requestFactory.setReadTimeout(Duration.ofMillis(timeoutMs));

        this.restClient = RestClient.builder()
                .baseUrl(baseUrl)
                .requestFactory(requestFactory)
                .build();
        this.minConfidence = minConfidence;
    }

    public Optional<String> predictCategory(String text) {
        try {
            PredictionResponse response = restClient.post()
                    .uri("/predict")
                    .contentType(MediaType.APPLICATION_JSON)
                    .body(Map.of("text", text))
                    .retrieve()
                    .body(PredictionResponse.class);

            if (response == null || response.category() == null) {
                log.warn("ML service returned an empty response");
                return Optional.empty();
            }
            if (!ALLOWED_CATEGORIES.contains(response.category())) {
                log.warn("ML service returned an unknown category: {}", response.category());
                return Optional.empty();
            }
            if (response.confidence() < minConfidence) {
                log.info("ML prediction '{}' ignored: confidence {} is below {}",
                        response.category(), response.confidence(), minConfidence);
                return Optional.empty();
            }
            return Optional.of(response.category());
        } catch (Exception ex) {
            log.warn("ML service call failed, saving without a category: {}", ex.getMessage());
            return Optional.empty();
        }
    }

    public record PredictionResponse(String category, double confidence) {
    }
}