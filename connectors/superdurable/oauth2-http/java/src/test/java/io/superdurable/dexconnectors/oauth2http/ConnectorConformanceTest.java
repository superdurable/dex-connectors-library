// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oauth2http;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.conformance.MutationScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;

import org.junit.jupiter.api.*;

import java.io.IOException;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.*;

class ConnectorConformanceTest {
    private static final String AUTHORITY = "http://127.0.0.1:12345";
    private static final String TOKEN = "conformance-access-token";

    @TestFactory
    Iterable<DynamicTest> replayGoRequests() throws IOException {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/oauth2-http/scenarios.json");
        JsonNode rows =
                OAuth2HttpClient.JSON.readTree(Paths.get(fixture).toFile()).required("scenarios");
        List<DynamicTest> tests = new ArrayList<>();
        for (JsonNode row : rows) {
            tests.add(DynamicTest.dynamicTest(row.required("name").asText(), () -> replay(row)));
        }
        assertFalse(tests.isEmpty());
        return tests;
    }

    private static void replay(JsonNode row) throws Exception {
        assertFalse(row.has("pending"));
        JsonNode rawInput = row.required("input");
        RecordedTransport transport =
                new RecordedTransport(
                        row.required("exchanges"), rawInput.path("idempotencyKeyHeader").asText());
        OAuth2HttpClient client =
                new OAuth2HttpClient(
                        new OAuth2HttpConfig(
                                AUTHORITY + "/authorize",
                                AUTHORITY + "/token",
                                Collections.singletonList("profile"),
                                "",
                                AUTHORITY + "/v1",
                                0,
                                null),
                        call ->
                                new OAuth2HttpCredentials(
                                        "client-id",
                                        new SecretString("test-client-secret"),
                                        new SecretString(TOKEN),
                                        new SecretString("test-refresh-token")),
                        transport);
        String operation = row.required("operation").asText();
        Call call =
                Call.create(
                        CallId.of(row.required("callId").asText()),
                        new ConnectionRef("oauth2-http", "oauth2-http"),
                        new OperationRef("oauth2-http", operation),
                        null,
                        1);
        switch (operation) {
            case "sendRequest":
                MutationScenarios.replay(
                        client.sendRequest(),
                        call,
                        OAuth2HttpClient.JSON.treeToValue(rawInput, SendRequestInput.class),
                        row,
                        () -> transport.attempted,
                        () -> transport.sent);
                break;
            case "postNonIdempotent":
                MutationScenarios.replay(
                        client.postNonIdempotent(),
                        call,
                        OAuth2HttpClient.JSON.treeToValue(rawInput, PostNonIdempotentInput.class),
                        row,
                        () -> transport.attempted,
                        () -> transport.sent);
                break;
            default:
                fail("Unexpected OAuth HTTP operation " + operation);
        }
    }

    private static final class RecordedTransport implements ProviderHttpTransport {
        private final JsonNode exchanges;
        private final String idempotencyHeader;
        private int attempted;
        private int sent;

        RecordedTransport(JsonNode exchanges, String idempotencyHeader) {
            this.exchanges = exchanges;
            this.idempotencyHeader = idempotencyHeader;
        }

        @Override
        public ProviderHttpResponse send(ProviderHttpRequest request) throws IOException {
            JsonNode expected = exchanges.get(attempted++);
            assertNotNull(expected, "unexpected provider request");
            assertEquals(expected.required("method").asText(), request.getMethod());
            URI uri = URI.create(request.getUrl());
            URI origin = URI.create(AUTHORITY);
            assertEquals(origin.getScheme(), uri.getScheme());
            assertEquals(origin.getRawAuthority(), uri.getRawAuthority());
            assertEquals("/v1" + expected.required("path").asText(), uri.getPath());
            assertNull(uri.getRawFragment());
            assertEquals(
                    expected.has("query")
                            ? expected.get("query")
                            : OAuth2HttpClient.JSON.createObjectNode(),
                    OAuth2HttpClient.JSON.valueToTree(queryParameters(uri.getRawQuery())));

            TreeMap<String, String> headers = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
            headers.putAll(request.getHeaders());
            String key = idempotencyHeader.isEmpty() ? null : headers.remove(idempotencyHeader);
            if ("derived".equals(expected.required("keyMode").asText()))
                assertEquals(expected.required("derivedKey").asText(), key);
            else {
                assertEquals("absent", expected.required("keyMode").asText());
                assertNull(key);
            }
            ObjectNode headerArray = OAuth2HttpClient.JSON.createObjectNode();
            headers.forEach((header, value) -> headerArray.putArray(header).add(value));
            assertEquals(expected.required("requestHeaders"), headerArray);
            byte[] body = request.getBody();
            if (!expected.has("requestBody")) assertTrue(body == null || body.length == 0);
            else if (expected.get("requestBody").isTextual())
                assertEquals(
                        expected.get("requestBody").textValue(),
                        new String(body, StandardCharsets.UTF_8));
            else assertEquals(expected.get("requestBody"), OAuth2HttpClient.JSON.readTree(body));
            if ("before-send".equals(expected.path("transportFailure").asText()))
                throw new ProviderTransportException(true, null, null);
            sent++;
            if ("after-send".equals(expected.path("transportFailure").asText()))
                throw new ProviderTransportException(false, null, null);

            Map<String, List<String>> responseHeaders = new HashMap<>();
            expected.path("headers")
                    .fields()
                    .forEachRemaining(
                            header ->
                                    responseHeaders.put(
                                            header.getKey(),
                                            Collections.singletonList(header.getValue().asText())));
            return ProviderHttpResponse.buffered(
                    expected.required("status").asInt(),
                    new ProviderHttpHeaders(responseHeaders),
                    expected.path("body").asText("").getBytes(StandardCharsets.UTF_8));
        }

        private static Map<String, List<String>> queryParameters(String raw) throws IOException {
            Map<String, List<String>> query = new HashMap<>();
            if (raw == null || raw.isEmpty()) return query;
            for (String pair : raw.split("&")) {
                String[] parts = pair.split("=", 2);
                String name = URLDecoder.decode(parts[0], "UTF-8");
                String value = parts.length > 1 ? URLDecoder.decode(parts[1], "UTF-8") : "";
                query.computeIfAbsent(name, ignored -> new ArrayList<>()).add(value);
            }
            return query;
        }
    }
}
