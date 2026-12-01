// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.sun.net.httpserver.HttpServer;

import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.*;
import java.util.concurrent.*;

class GenerationExchangeTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    private static TextGenerationRequest input() throws IOException {
        return JSON.readValue(
                "{\"messages\":[{\"role\":\"user\",\"text\":\"hello\"}]}",
                TextGenerationRequest.class);
    }

    @Test
    void claudePostDeliversFirstDeltaWhileProviderWaits() throws Exception {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        CountDownLatch delivered = new CountDownLatch(1);
        CompletableFuture<Void> completed = new CompletableFuture<>();
        server.createContext(
                "/gateway/v1/messages",
                exchange -> {
                    try {
                        assertEquals("POST", exchange.getRequestMethod());
                        assertEquals("/gateway/v1/messages", exchange.getRequestURI().toString());
                        assertEquals(
                                "Bearer example",
                                exchange.getRequestHeaders().getFirst("Authorization"));
                        assertEquals(
                                "wrkspc_test",
                                exchange.getRequestHeaders().getFirst("anthropic-workspace-id"));
                        assertEquals(
                                "2023-06-01",
                                exchange.getRequestHeaders().getFirst("anthropic-version"));
                        assertEquals(
                                "text/event-stream",
                                exchange.getRequestHeaders().getFirst("Accept"));
                        assertEquals(
                                "application/json",
                                exchange.getRequestHeaders().getFirst("Content-Type"));
                        JsonNode body = JSON.readTree(exchange.getRequestBody());
                        assertEquals("hello", body.at("/messages/0/content").asText());
                        assertTrue(body.required("stream").booleanValue());
                        exchange.getResponseHeaders()
                                .set("Content-Type", "Text/Event-Stream; charset=utf-8");
                        exchange.sendResponseHeaders(200, 0);
                        OutputStream stream = exchange.getResponseBody();
                        stream.write(
                                ("data: {\"type\":\"message_start\",\"message\":{}}\n\n"
                                     + "data:"
                                     + " {\"type\":\"content_block_start\",\"index\":0,\"content_block\":{\"type\":\"text\",\"text\":\"first\"}}\n\n")
                                        .getBytes(StandardCharsets.UTF_8));
                        stream.flush();
                        assertTrue(delivered.await(5, TimeUnit.SECONDS));
                        stream.write(
                                "data: {\"type\":\"message_stop\"}\n\n"
                                        .getBytes(StandardCharsets.UTF_8));
                        completed.complete(null);
                    } catch (Throwable error) {
                        completed.completeExceptionally(error);
                    } finally {
                        exchange.close();
                    }
                });
        server.start();
        try {
            String base = "http://127.0.0.1:" + server.getAddress().getPort() + "/gateway/";
            GenerationExchange request =
                    GenerationExchange.prepare(
                            GenerationExchange.Protocol.CLAUDE,
                            base,
                            "claude-opus-4-6",
                            "wrkspc_test",
                            input());
            ProviderHttpClient client =
                    new ProviderHttpClient(
                            Duration.ofSeconds(10), AddressPolicy.PRIVATE_NETWORK_HTTP);
            ProviderHttpResponse response = request.send(client, "example");
            ResponsesDecoder.Result result =
                    request.decodeSuccess(
                            response,
                            4096,
                            1024,
                            part -> {
                                assertEquals("first", part);
                                delivered.countDown();
                            });
            completed.get(5, TimeUnit.SECONDS);
            assertEquals("first", result.text);
        } finally {
            server.stop(0);
        }
    }

    @Test
    void gatewaysCanReturnBoundedJsonAndInvalidCredentialsFailBeforeTransport() throws Exception {
        for (GenerationExchange.Protocol protocol :
                Arrays.asList(
                        GenerationExchange.Protocol.RESPONSES,
                        GenerationExchange.Protocol.MESSAGES_GATEWAY)) {
            String endpoint = "http://127.0.0.1:1/";
            GenerationExchange request =
                    GenerationExchange.prepare(protocol, endpoint, "model", "", input());
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            request.send(
                                    ignored -> {
                                        throw new AssertionError("dispatched");
                                    },
                                    "bad\nvalue"));
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            GenerationExchange.prepare(
                                    protocol, endpoint, "model", "wrkspc_123", input()));
            String json =
                    protocol == GenerationExchange.Protocol.RESPONSES
                            ? "{\"id\":\"response\"}"
                            : "{\"type\":\"message\",\"id\":\"response\"}";
            byte[] body = json.getBytes(StandardCharsets.UTF_8);
            ProviderHttpHeaders headers =
                    new ProviderHttpHeaders(
                            Collections.singletonMap(
                                    "Content-Type", Collections.singletonList("application/json")));
            assertEquals(
                    "response",
                    request.decodeSuccess(
                                    ProviderHttpResponse.buffered(200, headers, body),
                                    body.length,
                                    128,
                                    part -> fail("unexpected delta"))
                            .responseId);
            assertThrows(
                    BodyTooLargeException.class,
                    () ->
                            request.decodeSuccess(
                                    ProviderHttpResponse.buffered(200, headers, body),
                                    body.length - 1,
                                    128,
                                    part -> {}));
        }
    }

    @Test
    void sendsRecordedResponsesAndMessagesExchanges() throws Exception {
        String path =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/llm/scenarios.json");
        int count = 0;
        for (JsonNode scenario : JSON.readTree(new File(path)).required("scenarios")) {
            for (JsonNode recorded : scenario.path("exchanges")) {
                String route = recorded.required("path").asText();
                GenerationExchange.Protocol protocol;
                if (route.equals("/responses")) protocol = GenerationExchange.Protocol.RESPONSES;
                else if (route.equals("/v1/messages"))
                    protocol = GenerationExchange.Protocol.MESSAGES_GATEWAY;
                else continue;
                TextGenerationRequest input =
                        JSON.treeToValue(scenario.required("input"), TextGenerationRequest.class);
                GenerationExchange exchange =
                        GenerationExchange.prepare(
                                protocol,
                                "https://example.test",
                                recorded.at("/requestBody/model").asText(),
                                "",
                                input);
                ProviderHttpTransport transport =
                        request -> {
                            assertEquals(recorded.required("method").asText(), request.getMethod());
                            assertEquals("https://example.test" + route, request.getUrl());
                            assertEquals(
                                    recorded.required("requestBody"),
                                    JSON.readTree(request.getBody()));
                            Map<String, String> actual =
                                    new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
                            actual.putAll(request.getHeaders());
                            JsonNode expected = recorded.required("requestHeaders");
                            assertEquals(expected.size(), actual.size());
                            expected.fields()
                                    .forEachRemaining(
                                            header ->
                                                    assertEquals(
                                                            header.getValue().get(0).asText(),
                                                            actual.get(header.getKey())));
                            if ("before-send".equals(recorded.path("transportFailure").asText()))
                                throw new ProviderTransportException(true, null, null);
                            Map<String, List<String>> headers = new LinkedHashMap<>();
                            recorded.required("headers")
                                    .fields()
                                    .forEachRemaining(
                                            header ->
                                                    headers.put(
                                                            header.getKey(),
                                                            Collections.singletonList(
                                                                    header.getValue().asText())));
                            return ProviderHttpResponse.buffered(
                                    recorded.required("status").asInt(),
                                    new ProviderHttpHeaders(headers),
                                    recorded.required("body")
                                            .asText()
                                            .getBytes(StandardCharsets.UTF_8));
                        };
                String credential =
                        recorded.at("/requestHeaders/Authorization/0")
                                .asText()
                                .substring("Bearer ".length());
                count++;
                StringBuilder written = new StringBuilder();
                QueryAttempt<TextGenerationResponse> outcome =
                        new GenerationOutcome(
                                        recorded.at("/requestBody/model").asText(),
                                        Receipt.newBuilder().provider("llm").build())
                                .execute(
                                        exchange,
                                        transport,
                                        input,
                                        credential,
                                        65536,
                                        4096,
                                        written::append);
                assertEquals(scenario.at("/expected/retry").asBoolean(), outcome.isRetry());
                if (outcome.isRetry()) {
                    assertEquals(
                            scenario.at("/expected/failureKind").asText(),
                            JSON.valueToTree(outcome.getFailure().getKind()).asText());
                    assertEquals(
                            scenario.at("/expected/retryAfterMs").asLong(),
                            outcome.getRetryAfter().toMillis());
                    assertEquals("", written.toString());
                    continue;
                }
                assertEquals(scenario.at("/expected/branch").asText(), outcome.getBranch());
                assertEquals(
                        scenario.at("/expected/output"),
                        JSON.readTree(JSON.writeValueAsBytes(outcome.getValue())));
                assertEquals(
                        outcome.getValue().responseId, outcome.getReceipt().getProviderObjectId());
                assertEquals(outcome.getValue().text, written.toString());
                assertEquals(
                        scenario.at("/expected/failureKind").asText(),
                        outcome.getFailure() == null
                                ? ""
                                : JSON.valueToTree(outcome.getFailure().getKind()).asText());
            }
        }
        assertEquals(20, count);
    }

    @Test
    void xaiCountsReasoningOnlyWhenNotAlreadyInReportedOutput() throws Exception {
        GenerationExchange exchange =
                GenerationExchange.prepare(
                        GenerationExchange.Protocol.XAI,
                        "https://example.test",
                        "grok-4.3",
                        "",
                        input());
        for (long[] counts :
                new long[][] {
                    {2, 3, 4, 9, 7},
                    {2, 7, 4, 9, 7},
                    {0, 0, 4, 0, 4},
                    {2, Long.MAX_VALUE, 4, 0, Long.MAX_VALUE}
                }) {
            for (boolean streaming : new boolean[] {false, true}) {
                com.fasterxml.jackson.databind.node.ObjectNode body = JSON.createObjectNode();
                body.putArray("choices")
                        .addObject()
                        .put("finish_reason", "end_turn")
                        .putObject(streaming ? "delta" : "message")
                        .put("content", "Hi");
                body.putObject("usage")
                        .put("prompt_tokens", counts[0])
                        .put("completion_tokens", counts[1])
                        .put("total_tokens", counts[3])
                        .putObject("completion_tokens_details")
                        .put("reasoning_tokens", counts[2]);
                String payload =
                        streaming ? "data: " + body + "\n\ndata: [DONE]\n\n" : body.toString();
                ProviderHttpHeaders headers =
                        new ProviderHttpHeaders(
                                Collections.singletonMap(
                                        "Content-Type",
                                        Collections.singletonList(
                                                streaming
                                                        ? "text/event-stream"
                                                        : "application/json")));
                ProviderHttpResponse response =
                        ProviderHttpResponse.buffered(
                                200, headers, payload.getBytes(StandardCharsets.UTF_8));
                assertEquals(
                        counts[4],
                        exchange.decodeSuccess(response, 65536, 4096, part -> {})
                                .usage
                                .outputTokens);
            }
        }
    }

    @Test
    void receiptsUseOnlySafeHeadersDeclaredByTheDialect() throws Exception {
        for (GenerationExchange.Protocol protocol :
                Arrays.asList(
                        GenerationExchange.Protocol.RESPONSES,
                        GenerationExchange.Protocol.GEMINI,
                        GenerationExchange.Protocol.MESSAGES_GATEWAY)) {
            for (int status :
                    protocol == GenerationExchange.Protocol.RESPONSES
                            ? new int[] {200, 401}
                            : new int[] {401}) {
                GenerationExchange exchange =
                        GenerationExchange.prepare(
                                protocol, "https://example.test", "gemini-2.5-flash", "", input());
                Map<String, List<String>> headers = new HashMap<>();
                for (String[] pair :
                        new String[][] {
                            {"X-Request-Id", "  req-safe  "},
                            {"X-Goog-Request-Id", "echo-key"},
                            {"request-id", "bad id"},
                            {"x-ratelimit-remaining-requests", "  3 of 5  "},
                            {"x-ratelimit-limit-tokens", "echo-key"},
                            {"x-ratelimit-reset-requests", "bad\rvalue"},
                            {
                                "x-ratelimit-remaining-tokens",
                                String.join("", Collections.nCopies(257, "0"))
                            },
                            {"x-unlisted", "private"}
                        }) headers.put(pair[0], Collections.singletonList(pair[1]));
                String body =
                        status == 200
                                ? "{\"status\":\"completed\",\"output\":[{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\"hello\"}]}]}"
                                : "{}";
                ProviderHttpResponse response =
                        ProviderHttpResponse.buffered(
                                status,
                                new ProviderHttpHeaders(headers),
                                body.getBytes(StandardCharsets.UTF_8));
                QueryAttempt<TextGenerationResponse> attempt =
                        new GenerationOutcome(
                                        "gemini-2.5-flash",
                                        Receipt.newBuilder().provider("llm").build())
                                .readResponse(
                                        exchange,
                                        response,
                                        input(),
                                        "echo-key",
                                        4096,
                                        512,
                                        part -> {});
                assertEquals(status == 200 ? "generated" : "providerRejected", attempt.getBranch());
                assertEquals(
                        protocol == GenerationExchange.Protocol.MESSAGES_GATEWAY ? "" : "req-safe",
                        attempt.getReceipt().getProviderRequestId());
                assertEquals(
                        protocol == GenerationExchange.Protocol.RESPONSES
                                ? Collections.singletonMap(
                                        "x-ratelimit-remaining-requests", "3 of 5")
                                : Collections.emptyMap(),
                        attempt.getReceipt().getMetadata());
            }
        }
    }

    @Test
    void namedConnectionsPrepareRequestsAndHonorRegionalLimits() throws Exception {
        for (String provider :
                Arrays.asList(
                        "openai",
                        "anthropic",
                        "gemini",
                        "qwen",
                        "deepseek",
                        "meta",
                        "mistral",
                        "kimi",
                        "xai")) {
            NamedProvider connection = NamedProvider.resolve(provider, "", "", 0);
            connection.prepare("", input());
            boolean deep = provider.equals("deepseek");
            assertEquals(deep ? 1170 : 870, connection.requestTimeout.getSeconds());
            assertEquals(deep ? 64 << 20 : 8 << 20, connection.maxResponseBytes);
            assertThrows(
                    IllegalArgumentException.class,
                    () -> NamedProvider.resolve(provider, "invalid", "", 0));
        }
        for (String[] route :
                new String[][] {
                    {"mistral", "eu", "https://api.eu.mistral.ai/v1"},
                    {"mistral", "us", "https://api.us.mistral.ai/v1"},
                    {"xai", "us", "https://us.api.x.ai/v1"},
                    {"kimi", "china", "https://api.moonshot.cn/v1"},
                    {
                        "qwen",
                        "hong-kong",
                        "https://cn-hongkong.dashscope.aliyuncs.com/compatible-mode/v1"
                    },
                    {"qwen", "china", "https://dashscope.aliyuncs.com/compatible-mode/v1"}
                }) {
            NamedProvider connection = NamedProvider.resolve(route[0], route[1], " override ", 17);
            assertEquals(route[2], connection.baseUrl);
            assertEquals("override", connection.model);
            assertEquals(17, connection.maxResponseBytes);
        }
        assertEquals(
                "gemini-2",
                NamedProvider.resolve("gemini", "global", " models/gemini-2 ", 0).model);
        assertThrows(
                IllegalArgumentException.class,
                () -> NamedProvider.resolve("gemini", "", "models/unknown/submodel", 0));
        assertThrows(
                IllegalArgumentException.class, () -> NamedProvider.resolve("openai", "", "", -1));
        assertThrows(
                IllegalArgumentException.class,
                () -> NamedProvider.resolve("openai-compatible", "", "", 0));
    }

    @Test
    void connectionModelPickerChecksCanonicalIdsAndContextWindows() throws Exception {
        assertEquals("gpt-6-sol", NamedProvider.resolve("openai", "", "", 0, null, null).model);
        NamedProvider.resolve(
                "openai",
                "",
                "",
                0,
                Arrays.asList("gpt-6-sol", "gateway=model"),
                Collections.singletonList("gateway=model= 100000000 "));
        NamedProvider gemini =
                NamedProvider.resolve(
                        "gemini",
                        "",
                        "",
                        0,
                        Collections.singletonList("models/gemini-3.5-flash-lite"),
                        Collections.singletonList("gemini-3.5-flash-lite=1"));
        TextGenerationRequest override =
                JSON.readValue(
                        "{\"model\":\"unlisted-model\",\"messages\":[{\"role\":\"user\",\"text\":\"hi\"}]}",
                        TextGenerationRequest.class);
        gemini.prepare("", override);
        for (String[][] invalid :
                new String[][][] {
                    {{"gpt-6-sol", "sensitive model"}, {}, {"models entry 2"}},
                    {{"gpt-6-sol", " gpt-6-sol "}, {}, {"entry 2 repeats"}},
                    {{"other"}, {}, {"must be one"}},
                    {{}, {"other=1"}, {"entry 1 names"}},
                    {{"gpt-6-sol"}, {"gpt-6-sol"}, {"<model ID>=<tokens>"}},
                    {{"gpt-6-sol"}, {"gpt-6-sol=1", "gpt-6-sol=2"}, {"entry 2 repeats"}}
                }) {
            String message =
                    assertThrows(
                                    IllegalArgumentException.class,
                                    () ->
                                            NamedProvider.resolve(
                                                    "openai",
                                                    "",
                                                    "",
                                                    0,
                                                    Arrays.asList(invalid[0]),
                                                    Arrays.asList(invalid[1])))
                            .getMessage();
            assertTrue(message.contains(invalid[2][0]));
            assertFalse(message.contains("sensitive model"));
        }
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        NamedProvider.resolve(
                                "openai",
                                "",
                                "",
                                0,
                                Collections.nCopies(101, "model"),
                                Collections.emptyList()));
        for (String tokens : Arrays.asList("0", "-1", "1.5", "100000001", "0000000001", "+1", "１"))
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            NamedProvider.resolve(
                                    "openai",
                                    "",
                                    "",
                                    0,
                                    Collections.singletonList("gpt-6-sol"),
                                    Collections.singletonList("gpt-6-sol=" + tokens)));
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        NamedProvider.resolve(
                                "gemini",
                                "",
                                "x",
                                0,
                                Arrays.asList("models/x", "x"),
                                Collections.emptyList()));
    }

    @Test
    void configuredGatewaysSendToTheSelectedProtocolRoot() throws Exception {
        for (String[] route :
                new String[][] {
                    {"openai-compatible", "", "/custom/v1", "/custom/v1/chat/completions"},
                    {"openai-compatible", "responses", "/custom/v1", "/custom/v1/responses"},
                    {"anthropic-compatible", "", "/custom", "/custom/v1/messages"}
                }) {
            HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            CompletableFuture<String> received = new CompletableFuture<>();
            server.createContext(
                    route[3],
                    exchange -> {
                        try {
                            received.complete(
                                    JSON.readTree(exchange.getRequestBody())
                                            .required("model")
                                            .asText());
                            String reply =
                                    route[3].endsWith("/responses")
                                            ? "{\"status\":\"completed\",\"output\":[{\"type\":\"message\",\"content\":[{\"type\":\"output_text\",\"text\":\"hello\"}]}]}"
                                            : route[3].endsWith("/messages")
                                                    ? "{\"type\":\"message\",\"stop_reason\":\"end_turn\",\"content\":[{\"type\":\"text\",\"text\":\"hello\"}]}"
                                                    : "{\"choices\":[{\"message\":{\"role\":\"assistant\",\"content\":\"hello\"},\"finish_reason\":\"stop\"}]}";
                            byte[] bytes = reply.getBytes(StandardCharsets.UTF_8);
                            exchange.getResponseHeaders().set("Content-Type", "application/json");
                            exchange.sendResponseHeaders(200, bytes.length);
                            exchange.getResponseBody().write(bytes);
                        } catch (Exception error) {
                            received.completeExceptionally(error);
                        } finally {
                            exchange.close();
                        }
                    });
            server.start();
            try {
                Gateway gateway =
                        Gateway.resolve(
                                route[0],
                                " http://127.0.0.1:"
                                        + server.getAddress().getPort()
                                        + route[2]
                                        + "/ ",
                                " gateway=model ",
                                route[1],
                                Collections.singletonList("gateway=model"),
                                Collections.singletonList("gateway=model=20"));
                ProviderHttpClient client = gateway.httpClient();
                assertEquals(AddressPolicy.LOOPBACK_ONLY, client.getAddressPolicy());
                com.fasterxml.jackson.databind.node.ObjectNode config =
                        JSON.createObjectNode()
                                .put("provider", route[0])
                                .put("openaiCompatibleApi", route[1])
                                .put(
                                        "baseUrl",
                                        " http://127.0.0.1:"
                                                + server.getAddress().getPort()
                                                + route[2]
                                                + "/ ")
                                .put("model", " gateway=model ");
                config.putArray("models").add("gateway=model");
                config.putArray("modelContextWindowTokens").add("gateway=model=20");
                GenerationConnection connection = GenerationConnection.fromConfiguration(config);
                StringBuilder streamed = new StringBuilder();
                QueryAttempt<TextGenerationResponse> result =
                        connection.generateText(
                                input(), "test", Receipt.newBuilder().build(), streamed::append);
                assertEquals("generated", result.getBranch());
                assertEquals("hello", result.getValue().text);
                assertEquals("hello", streamed.toString());
                assertEquals(route[0], result.getReceipt().getProvider());
                assertEquals("gateway=model", received.get(5, TimeUnit.SECONDS));
            } finally {
                server.stop(0);
            }
        }
    }

    @Test
    void gatewayConfigurationRejectsInvalidRootsAndLimitsLoopbackDials() {
        for (String[] entry :
                new String[][] {
                    {"openai-compatible", "https://example.test", "x", ""},
                    {"anthropic-compatible", "https://example.test/v1", "x", ""},
                    {"anthropic-compatible", "https://example.test/messages", "x", ""},
                    {"anthropic-compatible", "https://example.test", "x", "responses"},
                    {"openai-compatible", "https://example.test/v1", "", ""},
                    {"openai-compatible", "http://example.test/v1", "x", ""},
                    {"openai-compatible", "https://10.0.0.1/v1", "x", ""},
                    {"openai-compatible", "https://[fd00:ec2::254]/v1", "x", ""},
                    {"openai-compatible", "https://example.test/v1?key=sentinel", "x", ""}
                }) {
            IllegalArgumentException error =
                    assertThrows(
                            IllegalArgumentException.class,
                            () ->
                                    Gateway.resolve(
                                            entry[0], entry[1], entry[2], entry[3], null, null));
            assertFalse(error.getMessage().contains("sentinel"));
        }
        assertEquals(
                AddressPolicy.PUBLIC_HTTPS,
                Gateway.resolve("anthropic-compatible", "https://example.test", "x", "", null, null)
                        .httpClient()
                        .getAddressPolicy());
        for (String address : Arrays.asList("8.8.8.8", "10.0.0.1", "::", "169.254.169.254"))
            assertFalse(
                    ProviderHttp.addressRefusalReason(address, "https", AddressPolicy.LOOPBACK_ONLY)
                            .isEmpty());
    }

    @Test
    void manifestConfigurationRoutesRecordedDefectsBeforeDispatch() throws Exception {
        String path =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/llm/scenarios.json");
        int count = 0;
        for (JsonNode scenario : JSON.readTree(new File(path)).required("scenarios")) {
            if (!scenario.at("/expected/branch").asText().equals("defect")) continue;
            com.fasterxml.jackson.databind.node.ObjectNode config = JSON.createObjectNode();
            if (scenario.required("name").asText().equals("defect-all-fields"))
                config.put("provider", "openai");
            else
                config.put("provider", "anthropic-compatible")
                        .put("baseUrl", "http://127.0.0.1:1")
                        .put("model", "gateway-model");
            GenerationConnection connection = GenerationConnection.fromConfiguration(config);
            QueryAttempt<TextGenerationResponse> outcome =
                    connection.generateText(
                            JSON.treeToValue(
                                    scenario.required("input"), TextGenerationRequest.class),
                            "",
                            Receipt.newBuilder().build(),
                            text -> fail("unexpected stream output"));
            assertEquals(config.required("provider").asText(), outcome.getReceipt().getProvider());
            assertEquals("defect", outcome.getBranch());
            assertEquals(
                    scenario.at("/expected/output"),
                    JSON.readTree(JSON.writeValueAsBytes(outcome.getValue())));
            assertEquals(
                    scenario.at("/expected/failureKind"),
                    JSON.valueToTree(outcome.getFailure().getKind()));
            count++;
        }
        assertEquals(2, count);
        for (String json :
                Arrays.asList(
                        "{'provider':'openai','baseUrl':' '}",
                        "{'provider':'openai','openaiCompatibleApi':'responses'}",
                        "{'provider':'gemini','anthropicWorkspaceId':'wrkspc_test'}",
                        "{'provider':'anthropic','anthropicWorkspaceId':'invalid'}",
                        "{'provider':'openai','maxResponseBytes':'1'}",
                        "{'provider':'anthropic-compatible','region':'us','model':'m','baseUrl':'https://example.test'}",
                        "{'provider':'openai','api_key':'sentinel'}")) {
            JsonNode config = JSON.readTree(json.replace((char) 39, (char) 34));
            assertThrows(
                    IllegalArgumentException.class,
                    () -> GenerationConnection.fromConfiguration(config));
        }
    }
}
