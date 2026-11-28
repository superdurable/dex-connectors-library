// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.instagrambusiness;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

class ConnectorConformanceTest {
    private static final ObjectMapper JSON = new ObjectMapper();
    private static final String ORIGIN = "https://graph.facebook.com/v25.0";
    private static final String FIXTURE =
            "../../../../conformance/connectors/meta/instagram-business/scenarios.json";

    @TestFactory
    protected Iterable<DynamicTest> replayGoRecordings() throws IOException {
        String selected = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", FIXTURE);
        JsonNode scenarios = JSON.readTree(Paths.get(selected).toFile()).get("scenarios");
        assertTrue(scenarios.size() > 0);
        List<DynamicTest> tests = new java.util.ArrayList<>();
        for (JsonNode scenario : scenarios) {
            tests.add(
                    DynamicTest.dynamicTest(scenario.get("name").asText(), () -> replay(scenario)));
        }
        assertFalse(tests.isEmpty());
        return tests;
    }

    private void replay(JsonNode scenario) throws Exception {
        String name = scenario.get("name").asText();
        assertFalse(scenario.has("pending"), name + " is pending");
        String operation = scenario.get("operation").asText();
        RecordedProvider provider = new RecordedProvider(scenario.get("exchanges"), ORIGIN);
        Call call =
                Call.create(
                        CallId.of(scenario.get("callId").asText()),
                        new ConnectionRef("instagram-business", "instagram-business"),
                        new OperationRef("instagram-business", operation),
                        null,
                        1);
        JsonNode input = scenario.get("input");
        InstagramBusinessClient client =
                new InstagramBusinessClient(
                        ignored ->
                                new SecretString(
                                        name.endsWith("-missing-credential")
                                                ? ""
                                                : "test-instagram-token"),
                        ORIGIN,
                        provider,
                        (name.endsWith("-oversize") || name.endsWith("-oversize-throttle"))
                                ? 64
                                : 1048576);
        QueryAttempt<?> attempt;
        switch (operation) {
            case "getAccount":
                attempt =
                        client.getAccount()
                                .invoke(call, JSON.treeToValue(input, GetAccountInput.class));
                break;
            case "getMedia":
                attempt =
                        client.getMedia()
                                .invoke(call, JSON.treeToValue(input, GetMediaInput.class));
                break;
            case "listMedia":
                attempt =
                        client.listMedia()
                                .invoke(call, JSON.treeToValue(input, ListMediaInput.class));
                break;
            default:
                throw new AssertionError(operation);
        }
        JsonNode expected = scenario.get("expected");
        assertEquals(expected.get("branch").asText(), attempt.getBranch());
        assertEquals(expected.get("retry").asBoolean(), attempt.isRetry());
        assertFalse(expected.get("uncertain").asBoolean());
        assertEquals(expected.get("retryAfterMs").asLong(), attempt.getRetryAfter().toMillis());
        assertEquals(
                expected.get("failureKind").asText(),
                attempt.getFailure() == null ? "" : attempt.getFailure().getKind().name());
        if (expected.has("output"))
            assertEquals(
                    expected.get("output"),
                    JSON.readTree(JSON.writeValueAsBytes(attempt.getValue())));
        assertEquals(expected.get("requestCount").asInt(), provider.sent);
        assertEquals(provider.exchanges.size(), provider.attempted);
    }

    private static final class RecordedProvider implements ProviderHttpTransport {
        final JsonNode exchanges;
        int attempted;
        int sent;
        final String origin;

        RecordedProvider(JsonNode exchanges, String origin) {
            this.exchanges = exchanges;
            this.origin = origin;
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            JsonNode exchange = exchanges.get(attempted++);
            assertNotNull(exchange, "unexpected request");
            assertEquals("absent", exchange.get("keyMode").asText());
            assertEquals(exchange.get("method").asText(), request.getMethod());
            String[] url = request.getUrl().split("\\?", 2);
            assertEquals(origin + exchange.get("path").asText(), url[0]);
            Map<String, List<String>> parameters = new LinkedHashMap<>();
            if (url.length == 2) {
                for (String pair : url[1].split("&")) {
                    String[] parts = pair.split("=", 2);
                    String key = java.net.URLDecoder.decode(parts[0], "UTF-8");
                    parameters
                            .computeIfAbsent(key, ignored -> new java.util.ArrayList<>())
                            .add(java.net.URLDecoder.decode(parts[1], "UTF-8"));
                }
            }
            assertEquals(
                    exchange.has("query") ? exchange.get("query") : JSON.createObjectNode(),
                    JSON.valueToTree(parameters));
            Map<String, List<String>> headers = new LinkedHashMap<>();
            request.getHeaders()
                    .forEach((name, value) -> headers.put(name, Collections.singletonList(value)));
            assertEquals(exchange.get("requestHeaders"), JSON.valueToTree(headers));
            if (exchange.has("requestBody"))
                assertEquals(exchange.get("requestBody"), JSON.readTree(request.getBody()));
            else assertTrue(request.getBody() == null || request.getBody().length == 0);
            if ("before-send".equals(exchange.path("transportFailure").asText()))
                throw new IOException("fixture");
            sent++;
            if ("after-send".equals(exchange.path("transportFailure").asText()))
                throw new IOException("fixture");
            Map<String, List<String>> responseHeaders = new LinkedHashMap<>();
            exchange.path("headers")
                    .fields()
                    .forEachRemaining(entry ->
                            responseHeaders.put(
                                    entry.getKey(),
                                    Collections.singletonList(entry.getValue().asText())));
            return ProviderHttpResponse.buffered(
                    exchange.get("status").asInt(),
                    new ProviderHttpHeaders(responseHeaders),
                    exchange.path("body").asText("").getBytes(StandardCharsets.UTF_8));
        }
    }
}
