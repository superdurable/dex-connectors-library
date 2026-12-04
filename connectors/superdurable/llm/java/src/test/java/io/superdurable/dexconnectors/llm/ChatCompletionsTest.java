// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome.Disposition;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

class ChatCompletionsTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void chatCompletionsMatchGoCodec() throws Exception {
        try (InputStream input = getClass().getResourceAsStream("/chat-completions.json")) {
            assertNotNull(input);
            for (JsonNode scenario : JSON.readTree(input)) {
                byte[] body = scenario.required("body").asText().getBytes(StandardCharsets.UTF_8);
                String[] paths = {"/error/type", "/error/code"};
                ObjectNode actual = JSON.createObjectNode();
                ArrayNode parts = actual.putArray("deltas");
                try {
                    ResponsesDecoder.Result result =
                            scenario.required("stream").asBoolean()
                                    ? ChatCompletions.decodeStream(
                                            new ServerSentEventReader(
                                                    new ByteArrayInputStream(body), 65536, 4096),
                                            parts::add,
                                            paths)
                                    : ChatCompletions.decodeBody(body, paths);
                    actual.put("text", result.text)
                            .put("reason", result.providerFinishReason)
                            .put("id", result.responseId)
                            .put("model", result.servedModel)
                            .put("refusal", result.isRefusal);
                    actual.set("usage", JSON.valueToTree(result.usage));
                } catch (ResponsesDecoder.ReportedException error) {
                    actual.put("error", "reported")
                            .set("tokens", JSON.valueToTree(error.errorTokens));
                } catch (EOFException error) {
                    actual.put("error", "unexpectedEnd");
                } catch (IOException error) {
                    actual.put("error", "invalid");
                }
                assertEquals(
                        scenario.required("expected"),
                        JSON.readTree(JSON.writeValueAsBytes(actual)),
                        scenario.required("name").asText());
            }
        }
    }

    @Test
    void genericGatewayPreservesChatOrderAndSupportedSettings() throws Exception {
        ObjectNode input =
                (ObjectNode)
                        JSON.readTree(
                                "{\"instructions\":\"Be"
                                    + " concise.\",\"messages\":[{\"role\":\"user\",\"text\":\"Hi\"}],\"maxOutputTokens\":20,\"temperature\":2,\"structuredOutput\":{\"name\":\"answer\",\"schema\":{\"type\":\"object\",\"properties\":{},\"required\":[],\"additionalProperties\":false}}}");
        JsonNode body =
                ChatCompletions.encode(
                        JSON.treeToValue(input, TextGenerationRequest.class), "gateway");
        assertEquals("gateway", body.required("model").asText());
        assertEquals(20, body.required("max_tokens").asInt());
        assertEquals("json_object", body.at("/response_format/type").asText());
        assertEquals("system", body.at("/messages/0/role").asText());
        assertTrue(
                body.at("/messages/0/content")
                        .asText()
                        .startsWith("Be concise.\n\nRespond with only one JSON object"));
        assertEquals("user", body.at("/messages/1/role").asText());
        assertEquals("Hi", body.at("/messages/1/content").asText());
        assertTrue(body.required("stream").asBoolean());
        assertFalse(body.has("stream_options"));
        input.put("reasoningEffort", "high");
        assertThrows(
                IllegalArgumentException.class,
                () ->
                        ChatCompletions.encode(
                                JSON.treeToValue(input, TextGenerationRequest.class), "gateway"));
    }

    @Test
    void chatGatewayDispatchesAndDecodesTheNegotiatedMediaType() throws Exception {
        TextGenerationRequest input =
                JSON.readValue(
                        "{\"messages\":[{\"role\":\"user\",\"text\":\"hello\"}]}",
                        TextGenerationRequest.class);
        GenerationExchange exchange =
                GenerationExchange.prepare(
                        GenerationExchange.Protocol.CHAT_GATEWAY,
                        "https://example.test/v1/",
                        "guest-model",
                        "",
                        input);
        try (InputStream fixtures = getClass().getResourceAsStream("/chat-completions.json")) {
            for (JsonNode scenario : JSON.readTree(fixtures)) {
                String name = scenario.required("name").asText();
                if (!name.equals("typed text and usage") && !name.equals("stream terminal done"))
                    continue;
                ProviderHttpResponse response =
                        exchange.send(
                                request -> {
                                    assertEquals(
                                            "https://example.test/v1/chat/completions",
                                            request.getUrl());
                                    assertEquals("POST", request.getMethod());
                                    assertEquals(
                                            "Bearer example",
                                            request.getHeaders().get("Authorization"));
                                    assertEquals(
                                            "text/event-stream",
                                            request.getHeaders().get("Accept"));
                                    assertEquals(
                                            "application/json",
                                            request.getHeaders().get("Content-Type"));
                                    assertEquals(3, request.getHeaders().size());
                                    assertEquals(
                                            JSON.readTree(
                                                    "{\"model\":\"guest-model\",\"messages\":[{\"role\":\"user\",\"content\":\"hello\"}],\"stream\":true}"),
                                            JSON.readTree(request.getBody()));
                                    String media =
                                            scenario.required("stream").asBoolean()
                                                    ? "text/event-stream"
                                                    : "application/json";
                                    ProviderHttpHeaders headers =
                                            new ProviderHttpHeaders(
                                                    java.util.Collections.singletonMap(
                                                            "Content-Type",
                                                            java.util.Collections.singletonList(
                                                                    media)));
                                    return ProviderHttpResponse.buffered(
                                            200,
                                            headers,
                                            scenario.required("body")
                                                    .asText()
                                                    .getBytes(StandardCharsets.UTF_8));
                                },
                                "example");
                ArrayNode parts = JSON.createArrayNode();
                ResponsesDecoder.Result result =
                        exchange.decodeSuccess(response, 65536, 4096, parts::add);
                assertEquals(scenario.at("/expected/text").asText(), result.text);
                assertEquals(scenario.at("/expected/deltas"), parts);
            }
        }
    }

    @Test
    void namedProviderRequestsMatchGo() throws Exception {
        try (InputStream stream = getClass().getResourceAsStream("/chat-provider-requests.json")) {
            JsonNode fixtures = JSON.readTree(stream);
            for (JsonNode scenario : fixtures.required("cases")) {
                ObjectNode input = fixtures.required("input").deepCopy();
                if (scenario.has("temperature"))
                    input.set("temperature", scenario.get("temperature"));
                if (scenario.has("reasoningEffort"))
                    input.set("reasoningEffort", scenario.get("reasoningEffort"));
                ChatProvider provider =
                        ChatProvider.valueOf(
                                scenario.required("provider")
                                        .asText()
                                        .toUpperCase(java.util.Locale.ROOT));
                String model = scenario.required("model").asText();
                TextGenerationRequest request =
                        JSON.treeToValue(input, TextGenerationRequest.class);
                if (scenario.has("body"))
                    assertEquals(
                            scenario.required("body"),
                            JSON.readTree(
                                    JSON.writeValueAsBytes(
                                            ChatCompletions.encode(request, model, provider))),
                            scenario.toString());
                else
                    assertThrows(
                            IllegalArgumentException.class,
                            () -> ChatCompletions.encode(request, model, provider),
                            scenario.toString());
            }
        }
    }

    @Test
    void preservesProviderErrorRulePrecedence() {
        assertEquals(
                FailureKind.PROVIDER_REJECTION,
                ChatProvider.META.classifyError(501, Arrays.asList("server_error")).kind);
        assertEquals(
                FailureKind.RATE_LIMIT,
                ChatProvider.META.classifyError(null, Arrays.asList("rate_limit_exceeded")).kind);
        assertEquals(
                Disposition.BLOCKED,
                ChatProvider.META.classifyError(
                                400, Arrays.asList("server_error", "content_policy_violation"))
                        .disposition);
        assertEquals(
                FailureKind.AVAILABILITY,
                ChatProvider.KIMI.classifyError(
                                400,
                                Arrays.asList(
                                        "rate_limit_reached_error", "engine_overloaded_error"))
                        .kind);
        assertEquals(
                FailureKind.QUOTA_EXHAUSTED,
                ChatProvider.KIMI.classifyError(null, Arrays.asList("exceeded_current_quota_error"))
                        .kind);
        assertEquals(
                FailureKind.RATE_LIMIT,
                ChatProvider.QWEN.classifyError(429, Arrays.asList("Arrearage")).kind);
        assertEquals(
                FailureKind.QUOTA_EXHAUSTED,
                ChatProvider.QWEN.classifyError(400, Arrays.asList("Arrearage")).kind);
        assertEquals(
                Disposition.BLOCKED,
                ChatProvider.QWEN.classifyError(null, Arrays.asList("DataInspectionFailed"))
                        .disposition);
        assertEquals(
                Disposition.INVALID_RESPONSE,
                ChatProvider.XAI.classifyError(null, Arrays.asList("other")).disposition);
    }
}
