// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.heap;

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
    private static final String ORIGIN = "https://heapanalytics.com";
    private static final String FIXTURE = "../../../conformance/connectors/heap/scenarios.json";

    @TestFactory
    protected Iterable<DynamicTest> replayHeapMutations() throws IOException {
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
                        new ConnectionRef("heap", "heap"),
                        new OperationRef("heap", operation),
                        null,
                        1);
        JsonNode input = scenario.get("input");
        HeapClient client = new HeapClient("12345", ORIGIN, provider, 64);
        switch (operation) {
            case "setUserProperties":
                verify(
                        scenario,
                        call,
                        client.setUserProperties(),
                        JSON.treeToValue(input, SetUserPropertiesInput.class),
                        provider);
                break;
            case "setAccountProperties":
                verify(
                        scenario,
                        call,
                        client.setAccountProperties(),
                        JSON.treeToValue(input, SetAccountPropertiesInput.class),
                        provider);
                break;
            case "trackEvent":
                verify(
                        scenario,
                        call,
                        client.trackEvent(),
                        JSON.treeToValue(input, TrackEventInput.class),
                        provider);
                break;
            default:
                throw new AssertionError(operation);
        }
    }

    private <I, O> void verify(
            JsonNode scenario,
            Call call,
            Mutation<I, O> mutation,
            I input,
            RecordedProvider provider)
            throws Exception {
        assertEquals(
                scenario.get("idempotencyKey").asText(),
                mutation.idempotencyKey(call.getId(), input));
        JsonNode expected = scenario.get("expected");
        try {
            MutationResult<O> result = ConnectorOperations.runMutation(mutation, call, input);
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
            assertEquals(expected.get("failureKind").asText(), retry.getFailure().getKind().name());
            assertEquals(expected.get("retryAfterMs").asLong(), retry.getRetryAfter().toMillis());
        }
        assertFalse(expected.get("uncertain").asBoolean());
        assertEquals(expected.get("requestCount").asInt(), provider.sent);
        assertEquals(scenario.get("exchanges").size(), provider.attempted);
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
            assertEquals(origin + exchange.get("path").asText(), request.getUrl());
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
