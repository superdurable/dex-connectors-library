// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.*;
import io.superdurable.dexconnectors.sdk.textgen.*;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.nio.charset.StandardCharsets;

class GeminiGenerateContentTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    private JsonNode fixture() throws IOException {
        try (InputStream input = getClass().getResourceAsStream("/gemini.json")) {
            return JSON.readTree(input);
        }
    }

    @Test
    void geminiRequestsFollowGo() throws Exception {
        for (JsonNode scenario : fixture().required("requests")) {
            TextGenerationRequest input =
                    JSON.treeToValue(scenario.required("input"), TextGenerationRequest.class);
            String model = scenario.required("model").asText();
            if (!scenario.has("body")) {
                assertThrows(
                        IllegalArgumentException.class,
                        () ->
                                GenerationExchange.prepare(
                                        GenerationExchange.Protocol.GEMINI,
                                        "https://example.test/v1beta",
                                        model,
                                        "",
                                        input));
                continue;
            }
            GenerationExchange exchange =
                    GenerationExchange.prepare(
                            GenerationExchange.Protocol.GEMINI,
                            "https://example.test/v1beta",
                            model,
                            "",
                            input);
            ProviderHttpResponse response =
                    exchange.send(
                            request -> {
                                assertEquals(
                                        "https://example.test" + scenario.required("path").asText(),
                                        request.getUrl());
                                assertEquals("POST", request.getMethod());
                                assertEquals(
                                        scenario.required("body"),
                                        JSON.readTree(request.getBody()));
                                assertEquals("example", request.getHeaders().get("x-goog-api-key"));
                                assertFalse(request.getHeaders().containsKey("Authorization"));
                                assertEquals(
                                        "application/json", request.getHeaders().get("Accept"));
                                return ProviderHttpResponse.buffered(
                                        200,
                                        ProviderHttpHeaders.EMPTY,
                                        "{\"responseId\":\"sample\"}"
                                                .getBytes(StandardCharsets.UTF_8));
                            },
                            "example");
            assertEquals(
                    "sample",
                    exchange.decodeSuccess(
                                    response, 4096, 512, delta -> fail("non-streaming request"))
                            .responseId);
        }
    }

    @Test
    void geminiResponsesFollowGo() throws Exception {
        for (JsonNode scenario : fixture().required("responses")) {
            ObjectNode actual = JSON.createObjectNode();
            try {
                ResponsesDecoder.Result result =
                        GeminiGenerateContent.decodeBody(
                                JSON.writeValueAsBytes(scenario.required("body")));
                actual.put("text", result.text)
                        .put("reason", result.providerFinishReason)
                        .put("id", result.responseId)
                        .put("model", result.servedModel)
                        .set("usage", JSON.valueToTree(result.usage));
            } catch (ResponsesDecoder.ReportedException error) {
                actual.set("tokens", JSON.valueToTree(error.errorTokens));
            } catch (IOException invalid) {
                actual.put("invalid", true);
            }
            assertEquals(
                    scenario.required("expected"), JSON.readTree(JSON.writeValueAsBytes(actual)));
        }
    }

    @Test
    void googleRpcDelaysAndAuthenticationClassification() throws Exception {
        String[] values = {"37s", "0.000000001s", "7234.5s", "9999999999s", "-1s", "1.s", "0s"};
        long[] expected = {37000000000L, 1, 3600000000000L, 0, 0, 0, 0};
        for (int i = 0; i < values.length; i++) {
            byte[] body =
                    ("[{\"error\":{\"status\":\"INVALID_ARGUMENT\",\"details\":[{\"reason\":\"API_KEY_INVALID\"},{\"@type\":\"type.googleapis.com/google.rpc.RetryInfo\",\"retryDelay\":\""
                                    + values[i]
                                    + "\"}]}}]")
                            .getBytes(StandardCharsets.UTF_8);
            assertEquals(expected[i], GeminiGenerateContent.retryDelay(body).toNanos());
            assertEquals(
                    FailureKind.AUTHENTICATION,
                    GeminiGenerateContent.classifyError(
                                    400, GeminiGenerateContent.errorTokens(body))
                            .kind);
        }
    }

    @Test
    void candidateOtherAndPromptOtherHaveDistinctOutcomes() {
        assertFalse(GeminiGenerateContent.finishReason("OTHER").isPresent());
        assertEquals(
                "contentPolicy", GeminiGenerateContent.finishReason("blockReason:OTHER").get());
        assertEquals("stop", GeminiGenerateContent.finishReason("STOP").get());
        assertEquals("length", GeminiGenerateContent.finishReason("MAX_TOKENS").get());
        assertEquals(
                "contentPolicy",
                GeminiGenerateContent.finishReason("blockReason:UNDOCUMENTED").get());
        assertEquals("contentPolicy", GeminiGenerateContent.finishReason("ESCALATION").get());
    }
}
