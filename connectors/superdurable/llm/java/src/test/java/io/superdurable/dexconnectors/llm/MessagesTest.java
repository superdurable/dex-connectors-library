// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.textgen.TextGenerationRequest;

import org.junit.jupiter.api.Test;

import java.nio.file.Paths;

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
}
