// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.klaviyo;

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
    private static final String ORIGIN = "https://a.klaviyo.com";
    private static final String FIXTURE = "../../../conformance/connectors/klaviyo/scenarios.json";

    @TestFactory
    protected Iterable<DynamicTest> replayQueriesAndEventSubmission() throws IOException {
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
                        new ConnectionRef("klaviyo", "klaviyo"),
                        new OperationRef("klaviyo", operation),
                        null,
                        1);
        JsonNode input = scenario.get("input");
        KlaviyoClient client =
                new KlaviyoClient(
                        ignored -> new SecretString("pk_test_key"),
                        ORIGIN + "/api",
                        provider,
                        name.endsWith("-smallLimit") ? 16 : 2 << 20);
        if (operation.equals("createEvent")) {
            CreateEventInput event = JSON.treeToValue(input, CreateEventInput.class);
            Mutation<CreateEventInput, EventAcceptance> mutation = client.createEvent();
            assertEquals(
                    scenario.get("idempotencyKey").asText(),
                    mutation.idempotencyKey(call.getId(), event));
            JsonNode expected = scenario.get("expected");
            try {
                MutationResult<EventAcceptance> result =
                        ConnectorOperations.runMutation(mutation, call, event);
                assertFalse(expected.get("retry").asBoolean());
                assertEquals(expected.get("branch").asText(), result.getBranch());
                assertEquals(expected.get("output"), JSON.valueToTree(result.getValue()));
                assertEquals(
                        expected.get("failureKind").asText(),
                        result.getFailure() == null ? "" : result.getFailure().getKind().name());
                assertEquals(
                        scenario.get("idempotencyKey").asText(),
                        result.getReceipt().getIdempotencyKey());
            } catch (RetryException retry) {
                assertTrue(expected.get("retry").asBoolean());
                assertEquals(
                        expected.get("failureKind").asText(), retry.getFailure().getKind().name());
                assertEquals(
                        expected.get("retryAfterMs").asLong(), retry.getRetryAfter().toMillis());
            }
            assertFalse(expected.get("uncertain").asBoolean());
            assertEquals(expected.get("requestCount").asInt(), provider.sent);
            assertEquals(scenario.get("exchanges").size(), provider.attempted);
            return;
        }
        QueryAttempt<?> attempt;
        switch (operation) {
            case "getProfile":
                attempt =
                        client.getProfile()
                                .invoke(call, JSON.treeToValue(input, GetProfileInput.class));
                break;
            case "listProfiles":
                attempt =
                        client.listProfiles()
                                .invoke(call, JSON.treeToValue(input, ListProfilesInput.class));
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
            assertTrue(url[0].startsWith(origin + "/"));
            assertEquals(exchange.get("path").asText(), java.net.URI.create(url[0]).getPath());
            if (exchange.get("path").asText().endsWith("profile,one;two!"))
                assertTrue(url[0].endsWith("profile%2Cone%3Btwo%21"));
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
