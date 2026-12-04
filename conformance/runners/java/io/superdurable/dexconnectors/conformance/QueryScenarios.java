// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.conformance;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.DynamicTest;
import org.junit.jupiter.api.TestFactory;
import static org.junit.jupiter.api.Assertions.*;

/** Replay recorded Query HTTP exchanges and compare complete Query outcomes. */
public abstract class QueryScenarios {
    private final String fixture;
    private final String origin;
    private final String connector;
    private final java.util.Set<String> operations;
    private final String key;
    private final String missingKeyCase;
    private final String smallBodyCase;

    protected QueryScenarios(String fixture, String origin, String connector, String operation, String key, String missingKeyCase, String smallBodyCase) {
        this(fixture, origin, connector, Collections.singleton(operation), key, missingKeyCase, smallBodyCase);
    }

    /** Replay each recorded operation using its own call identity. */
    protected QueryScenarios(String fixture, String origin, String connector, java.util.Set<String> operations, String key, String missingKeyCase, String smallBodyCase) {
        this.fixture = fixture;
        this.origin = origin;
        this.connector = connector;
        this.key = key;
        this.operations = new java.util.HashSet<>(operations);
        this.missingKeyCase = missingKeyCase;
        this.smallBodyCase = smallBodyCase;
    }

    protected abstract QueryAttempt<?> invokeScenario(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
                                              ProviderHttpTransport transport, int limit) throws Exception;

    private static final ObjectMapper JSON = new ObjectMapper().enable(com.fasterxml.jackson.databind.DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);

    @TestFactory protected Iterable<DynamicTest> replayQuery() throws IOException {
        String selected = System.getenv().getOrDefault("CONNECTOR_CONFORMANCE_FIXTURE", fixture);
        JsonNode scenarios = JSON.readTree(Paths.get(selected).toFile()).get("scenarios");
        assertTrue(scenarios.size() > 0);
        List<DynamicTest> tests = new java.util.ArrayList<>();
        for (JsonNode scenario : scenarios) {
            String operation = scenario.required("operation").asText();
            if (!includesOperation(operation) || isMutationScenario(operation)) continue;
            tests.add(DynamicTest.dynamicTest(scenario.get("name").asText(), () -> replay(scenario)));
        }
        assertFalse(tests.isEmpty(), "fixture contains no query scenarios");
        return tests;
    }

    /** Select operations implemented by this package when replaying a broader Go fixture. */
    protected boolean includesOperation(String operation) {
        return true;
    }

    /** Mixed-operation fixtures replay Mutations with a Mutation runner. */
    protected boolean isMutationScenario(String operation) {
        return false;
    }

    /** Return true when this operation replayed its complete mutation checkpoint history. */
    protected boolean replayMutation(Call call, JsonNode scenario, CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport, java.util.function.IntSupplier attempted, java.util.function.IntSupplier sent) throws Exception {
        return false;
    }

    private void replay(JsonNode scenario) throws Exception {
        String name = scenario.get("name").asText();
        assertFalse(scenario.has("pending"), name + " is pending");
        String operation = scenario.get("operation").asText();
        assertTrue(operations.contains(operation), "Unexpected operation: " + operation);
        RecordedProvider provider = new RecordedProvider(scenario.get("exchanges"));
        Call call = Call.create(CallId.of(scenario.get("callId").asText()), new ConnectionRef(connector, connector),
                new OperationRef(connector, operation), null, 1);
        CredentialProvider<SecretString> credentials =
                ignored -> new SecretString(name.equals(missingKeyCase) ? "" : key);
        if (replayMutation(call, scenario, credentials, provider, () -> provider.attempted, () -> provider.sent)) return;
        int limit = smallBodyCase.equals(name) ? 16 : 1 << 20;
        JsonNode intermediate = scenario.path("intermediate");
        assertEquals(scenario.path("attempts").asInt(1), intermediate.size() + 1);
        for (JsonNode decision : intermediate) {
            QueryAttempt<?> retry = invokeScenario(call, scenario, credentials, provider, limit);
            assertTrue(retry.isRetry());
            assertEquals(decision.get("failureKind").asText(), retry.getFailure().getKind().name());
            assertEquals(decision.get("retryAfterMs").asLong(), retry.getRetryAfter().toMillis());
            assertEquals(decision.get("exchangeCount").asInt(), provider.attempted);
        }
        QueryAttempt<?> attempt = invokeScenario(call, scenario, credentials, provider, limit);
        JsonNode expected = scenario.get("expected");
        assertEquals(expected.get("branch").asText(), attempt.getBranch());
        assertEquals(expected.get("retry").asBoolean(), attempt.isRetry());
        assertFalse(expected.get("uncertain").asBoolean());
        assertEquals(expected.get("retryAfterMs").asLong(), attempt.getRetryAfter().toMillis());
        assertEquals(expected.get("failureKind").asText(), attempt.getFailure() == null ? "" : attempt.getFailure().getKind().name());
        if (expected.has("output")) {
            JsonNode output = JSON.readTree(JSON.writeValueAsBytes(attempt.getValue()));
            assertTrue(expected.get("output").equals(QueryScenarios::compareJsonValues, output),
                    () -> name + ": expected " + expected.get("output") + ", got " + output);
        }
        assertEquals(expected.get("requestCount").asInt(), provider.sent);
        assertEquals(provider.exchanges.size(), provider.attempted);
    }

    private static int compareJsonValues(JsonNode left, JsonNode right) {
        if (left.isNumber() && right.isNumber()) return left.decimalValue().compareTo(right.decimalValue());
        return left.equals(right) ? 0 : 1;
    }

    private static Map<String, List<String>> decodedParameters(String form) throws IOException {
        Map<String, List<String>> parameters = new LinkedHashMap<>();
        if (form.isEmpty()) return parameters;
        for (String pair : form.split("&")) {
            String[] parts = pair.split("=", 2);
            String key = java.net.URLDecoder.decode(parts[0], "UTF-8");
            String value = java.net.URLDecoder.decode(parts.length == 2 ? parts[1] : "", "UTF-8");
            parameters.computeIfAbsent(key, ignored -> new java.util.ArrayList<>()).add(value);
        }
        return parameters;
    }

    /** Return the expected provider origin for the recorded path. */
    protected String requestOrigin(String path) { return origin; }

    /** Return the recorded field values for a header represented as one string by the Java SDK. */
    protected List<String> recordedHeaderValues(String name, String value) { return Collections.singletonList(value); }

    private final class RecordedProvider implements ProviderHttpTransport {
        final JsonNode exchanges;
        int attempted;
        int sent;
        RecordedProvider(JsonNode exchanges) { this.exchanges = exchanges; }

        @Override public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            JsonNode exchange = exchanges.get(attempted++);
            assertNotNull(exchange, "unexpected request");
            assertEquals("absent", exchange.get("keyMode").asText());
            assertEquals(exchange.get("method").asText(), request.getMethod());
            String[] url = request.getUrl().split("\\?", 2);
            java.net.URI endpoint = java.net.URI.create(url[0]);
            java.net.URI base = java.net.URI.create(requestOrigin(exchange.required("path").asText()));
            assertEquals(base.getScheme(), endpoint.getScheme());
            assertEquals(base.getRawAuthority(), endpoint.getRawAuthority());
            assertNull(endpoint.getRawFragment());
            assertEquals(base.getPath() + exchange.get("path").asText(), endpoint.getPath());
            Map<String, List<String>> parameters = decodedParameters(url.length == 2 ? url[1] : "");
            assertEquals(exchange.has("query") ? exchange.get("query") : JSON.createObjectNode(), JSON.valueToTree(parameters));
            Map<String, List<String>> headers = new LinkedHashMap<>();
            request.getHeaders().forEach((name, value) -> headers.put(name, recordedHeaderValues(name, value)));
            JsonNode multipart = exchange.path("requestBody").get("$multipart");
            String mediaType = exchange.at("/requestHeaders/Content-Type/0").asText();
            if (multipart != null && ("multipart/form-data".equals(mediaType) || "multipart/related".equals(mediaType))) {
                assertTrue(headers.containsKey("Content-Type"), "missing multipart Content-Type");
                MultipartForm.assertParts(mediaType, headers.get("Content-Type").get(0), request.getBody(), multipart);
                headers.put("Content-Type", Collections.singletonList(mediaType));
            } else if (exchange.has("form")) {
                assertEquals(exchange.get("form"), JSON.valueToTree(decodedParameters(new String(request.getBody(), StandardCharsets.UTF_8))));
            } else if (exchange.has("requestBody")) {
                JsonNode expected = exchange.get("requestBody");
                JsonNode actual = JSON.readTree(request.getBody());
                assertTrue(expected.equals(QueryScenarios::compareJsonValues, actual),
                        () -> "Expected request " + expected + " but received " + actual);
            } else {
                assertTrue(request.getBody() == null || request.getBody().length == 0);
            }
            assertEquals(exchange.get("requestHeaders"), JSON.valueToTree(headers));
            if ("before-send".equals(exchange.path("transportFailure").asText())) throw new ProviderTransportException(true, null, null);
            sent++;
            if ("after-send".equals(exchange.path("transportFailure").asText())) throw new ProviderTransportException(false, null, null);
            Map<String, List<String>> responseHeaders = new LinkedHashMap<>();
            exchange.path("headers").fields().forEachRemaining(entry ->
                    responseHeaders.put(entry.getKey(), Collections.singletonList(entry.getValue().asText())));
            return ProviderHttpResponse.buffered(exchange.get("status").asInt(), new ProviderHttpHeaders(responseHeaders),
                    exchange.path("body").asText("").getBytes(StandardCharsets.UTF_8));
        }
    }
}
