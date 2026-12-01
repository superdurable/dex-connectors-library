// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.FailureKind;
import io.superdurable.dexconnectors.sdk.providerhttp.ServerSentEventReader;
import io.superdurable.dexconnectors.sdk.textgen.ErrorOutcome;
import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import org.junit.jupiter.api.Test;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Paths;
import java.util.*;

class MessagesTest {
    private static final ObjectMapper JSON = new ObjectMapper();

    @Test
    void gatewayRequestsMatchGoRecordings() throws Exception {
        String fixture =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/llm/scenarios.json");
        int count = 0;
        for (JsonNode scenario : JSON.readTree(Paths.get(fixture).toFile()).required("scenarios")) {
            for (JsonNode exchange : scenario.path("exchanges")) {
                if (!exchange.path("path").asText().equals("/v1/messages")) continue;
                JsonNode expected = exchange.required("requestBody");
                TextGenerationRequest input =
                        JSON.treeToValue(scenario.required("input"), TextGenerationRequest.class);
                assertEquals(
                        expected,
                        JSON.readTree(
                                JSON.writeValueAsBytes(
                                        MessagesRequest.encode(
                                                input,
                                                expected.required("model").asText(),
                                                MessagesRequest.Provider.COMPATIBLE))));
                count++;
            }
        }
        assertEquals(7, count);
    }

    @Test
    void claudeTransformsSchemaAndChecksModelControls() throws Exception {
        ObjectNode request =
                (ObjectNode)
                        JSON.readTree(
                                "{\"messages\":[{\"role\":\"user\",\"text\":\"go\"}],\"temperature\":0.5,\"reasoningEffort\":\"high\",\"structuredOutput\":{\"name\":\"reply\",\"description\":\"Answer\",\"schema\":{\"type\":\"object\",\"properties\":{\"x\":{\"type\":\"string\",\"maxLength\":7}},\"required\":[\"x\"],\"additionalProperties\":false}}}");
        TextGenerationRequest input = JSON.treeToValue(request, TextGenerationRequest.class);
        MessagesRequest.Provider provider = MessagesRequest.Provider.ANTHROPIC;
        JsonNode config =
                MessagesRequest.encode(input, "claude-opus-4-5-20251101", provider)
                        .required("output_config");
        assertEquals("high", config.required("effort").asText());
        JsonNode schema = config.at("/format/schema");
        assertEquals("Answer", schema.required("description").asText());
        assertEquals("(maxLength: 7)", schema.at("/properties/x/description").asText());
        assertTrue(schema.at("/properties/x/maxLength").isMissingNode());
        assertThrows(
                IllegalArgumentException.class,
                () -> MessagesRequest.encode(input, "claude-haiku-4-5", provider));
        assertThrows(
                IllegalArgumentException.class,
                () -> MessagesRequest.encode(input, "new-model", provider));
        request.put("temperature", 1).put("reasoningEffort", "xhigh");
        TextGenerationRequest extraHigh = JSON.treeToValue(request, TextGenerationRequest.class);
        assertDoesNotThrow(() -> MessagesRequest.encode(extraHigh, "new-model", provider));
        assertThrows(
                IllegalArgumentException.class,
                () -> MessagesRequest.encode(extraHigh, "claude-opus-4-6", provider));
    }

    @Test
    void decodesAllRecordedMessagesResponses() throws Exception {
        String path =
                System.getenv()
                        .getOrDefault(
                                "CONNECTOR_CONFORMANCE_FIXTURE",
                                "../../../../conformance/connectors/superdurable/llm/scenarios.json");
        int count = 0;
        for (JsonNode scenario : JSON.readTree(Paths.get(path).toFile()).required("scenarios")) {
            JsonNode exchange = scenario.path("exchanges").path(0);
            if (!"/v1/messages".equals(exchange.path("path").asText())) continue;
            count++;
            String body = exchange.required("body").asText();
            byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
            int status = exchange.required("status").asInt();
            if (status != 200) {
                ResponsesDecoder.ReportedException error =
                        assertThrows(
                                ResponsesDecoder.ReportedException.class,
                                () -> MessagesDecoder.decodeBody(bytes));
                ErrorOutcome outcome = MessagesDecoder.classifyError(status, error.errorTokens);
                assertEquals(ErrorOutcome.fromHttpStatus(status).kind, outcome.kind);
                assertEquals(ErrorOutcome.fromHttpStatus(status).disposition, outcome.disposition);
                continue;
            }
            ResponsesDecoder.Result result;
            if (body.startsWith("event:")) {
                List<String> parts = new ArrayList<>();
                result =
                        MessagesDecoder.decodeStream(
                                new ServerSentEventReader(
                                        new ByteArrayInputStream(bytes), bytes.length, 4096),
                                parts::add);
                assertEquals(Arrays.asList("Hello ", "gateway."), parts);
            } else result = MessagesDecoder.decodeBody(bytes);
            JsonNode output = scenario.required("expected").required("output");
            assertEquals(output.required("text").asText(), result.text);
            assertEquals(output.required("servedModel").asText(), result.servedModel);
            assertEquals(output.required("responseId").asText(), result.responseId);
            assertEquals(
                    output.required("providerFinishReason").asText(), result.providerFinishReason);
            assertEquals(
                    output.required("finishReason").asText().equals("refusal"), result.isRefusal);
            assertEquals(
                    output.required("usage"), JSON.readTree(JSON.writeValueAsBytes(result.usage)));
        }
        assertEquals(7, count);
    }

    @Test
    void validatesStreamOrderUsageAndErrorPrecedence() throws Exception {
        for (String event :
                Arrays.asList(
                        "{\"type\":\"message_stop\"}",
                        "{\"type\":\"message_start\",\"message\":{}}")) {
            byte[] bytes = ("data: " + event + "\n\n").getBytes(StandardCharsets.UTF_8);
            assertThrows(
                    IOException.class,
                    () ->
                            MessagesDecoder.decodeStream(
                                    new ServerSentEventReader(
                                            new ByteArrayInputStream(bytes), 1024, 1024),
                                    part -> {}));
        }
        String body =
                "{\"type\":\"message\",\"content\":[{\"type\":\"thinking\",\"thinking\":\"private\"},{\"type\":\"text\",\"text\":\"ok\"}],\"usage\":{\"input_tokens\":4,\"cache_creation_input_tokens\":3,\"cache_read_input_tokens\":2,\"output_tokens\":8,\"output_tokens_details\":{\"thinking_tokens\":2}}}";
        ResponsesDecoder.Result result =
                MessagesDecoder.decodeBody(body.getBytes(StandardCharsets.UTF_8));
        assertEquals("ok", result.text);
        assertEquals(17, result.usage.totalTokens);
        assertEquals(2, result.usage.cachedInputTokens);
        assertEquals(2, result.usage.reasoningTokens);
        for (String usage :
                Arrays.asList(
                        "{\"input_tokens\":9223372036854775807,\"output_tokens\":1}",
                        "{\"cache_creation_input_tokens\":-1}")) {
            byte[] bytes =
                    ("{\"type\":\"message\",\"usage\":" + usage + "}")
                            .getBytes(StandardCharsets.UTF_8);
            assertThrows(IOException.class, () -> MessagesDecoder.decodeBody(bytes));
        }
        assertEquals(
                FailureKind.PROVIDER_REJECTION,
                MessagesDecoder.classifyError(501, Collections.singletonList("api_error")).kind);
        assertEquals(
                FailureKind.QUOTA_EXHAUSTED,
                MessagesDecoder.classifyError(
                                429, Collections.singletonList("enforced_spend_limit_reached"))
                        .kind);
    }
}
