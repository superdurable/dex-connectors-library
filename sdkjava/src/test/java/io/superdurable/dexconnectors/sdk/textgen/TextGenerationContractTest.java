// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sdk.textgen;

import static org.junit.jupiter.api.Assertions.*;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.sdk.ConformanceFixtures;

import org.junit.jupiter.api.Test;

import java.nio.file.Path;
import java.util.Collections;

class TextGenerationContractTest {
    private static final ObjectMapper JSON = ConformanceFixtures.MAPPER;

    @Test
    void replaysModelIdRulesAndFallback() throws Exception {
        Path root =
                ConformanceFixtures.directory().toPath().toAbsolutePath().normalize().getParent();
        JsonNode cases =
                JSON.readTree(
                                root.resolve(
                                                "sdkgo/textgen/textgentest/testdata/model_id_cases.json")
                                        .toFile())
                        .required("cases");
        for (JsonNode item : cases) {
            ModelIdRule rule;
            switch (item.required("rule").asText()) {
                case "body":
                    rule = ModelIdRule.BODY;
                    break;
                case "pathSegment":
                    rule = ModelIdRule.PATH_SEGMENT;
                    break;
                default:
                    throw new AssertionError("Unknown model rule");
            }
            String input = item.required("input").asText();
            for (String[] pair : new String[][] {{input, ""}, {" ", input}}) {
                if (item.required("valid").asBoolean())
                    assertEquals(
                            item.required("modelId").asText(),
                            rule.resolve(pair[0], pair[1]),
                            item.get("name").asText());
                else
                    assertThrows(
                            IllegalArgumentException.class, () -> rule.resolve(pair[0], pair[1]));
            }
        }
        assertEquals("override", ModelIdRule.BODY.resolve("override", "connection"));
    }

    @Test
    void roundTripsGoRecordings() throws Exception {
        JsonNode cases =
                ConformanceFixtures.load("connectors/superdurable/llm/scenarios")
                        .required("scenarios");
        assertTrue(cases.size() > 0);
        for (JsonNode item : cases) {
            JsonNode input = item.required("input");
            ConformanceFixtures.assertEncodes(
                    input, JSON.treeToValue(input, TextGenerationRequest.class));
            JsonNode output = item.get("expected").get("output");
            if (output != null && !output.isNull())
                ConformanceFixtures.assertEncodes(
                        output, JSON.treeToValue(output, TextGenerationResponse.class));
        }
    }

    @Test
    void validatesConversationAndUsage() throws Exception {
        for (String input :
                new String[] {
                    "{}",
                    "{\"messages\":[{\"role\":\"system\",\"text\":\"private prompt\"}]}",
                    "{\"messages\":[{\"role\":\"user\",\"text\":\"\"}]}",
                    "{\"messages\":[{\"role\":\"user\",\"text\":\"x\"}],\"maxOutputTokens\":-1}"
                }) {
            assertThrows(
                    IllegalArgumentException.class,
                    () ->
                            JSON.readValue(input, TextGenerationRequest.class)
                                    .validateConversation());
        }
        TextGenerationRequest request =
                new TextGenerationRequest(
                        "",
                        "",
                        Collections.singletonList(new Message("assistant", "previous answer")),
                        null,
                        0,
                        0.0,
                        "");
        request.validateConversation();
        assertEquals(0.0, JSON.valueToTree(request).required("temperature").doubleValue());
        assertEquals(8, new Usage(5, 0, 3, 0, 0).complete().totalTokens);
        assertThrows(IllegalArgumentException.class, () -> new Usage(5, -1, 3, 0, 0).complete());
        assertThrows(
                ArithmeticException.class, () -> new Usage(Long.MAX_VALUE, 0, 1, 0, 0).complete());
    }

    @Test
    void validatesThePortableStructuredOutputContract() throws Exception {
        for (JsonNode item : ConformanceFixtures.load("textgen/requests").required("cases")) {
            TextGenerationRequest input =
                    JSON.treeToValue(item.required("request"), TextGenerationRequest.class);
            if (item.required("valid").booleanValue())
                assertDoesNotThrow(input::validatePortableRequest, item.required("name").asText());
            else
                assertThrows(
                        IllegalArgumentException.class,
                        input::validatePortableRequest,
                        item.required("name").asText());
        }
    }

    @Test
    void acceptsOnlyAnswersMatchingTheGoSchema() throws Exception {
        for (JsonNode item : ConformanceFixtures.load("textgen/answers").required("cases")) {
            JsonNode schema = item.required("schema");
            StructuredOutput structured =
                    schema.isNull()
                            ? null
                            : new StructuredOutput("answer", "", (ObjectNode) schema);
            TextGenerationRequest input =
                    new TextGenerationRequest(
                            "", "", Collections.emptyList(), structured, 0, null, "");
            String text = item.required("text").textValue();
            if (item.required("expected").isNull())
                assertThrows(
                        IllegalArgumentException.class,
                        () -> input.extractStructuredAnswer(text),
                        item.get("name").textValue());
            else
                assertEquals(
                        item.get("expected").textValue(),
                        input.extractStructuredAnswer(text),
                        item.get("name").textValue());
        }
    }

    @Test
    void retainsDecimalSchemaBoundsWhenTheCallerUsesTheDefaultMapper() throws Exception {
        String source =
                "{\"messages\":[{\"role\":\"user\",\"text\":\"x\"}],\"structuredOutput\":{\"name\":\"answer\",\"schema\":{\"type\":\"object\",\"properties\":{\"x\":{\"type\":\"number\",\"maximum\":0.1000000000000000001}},\"required\":[\"x\"],\"additionalProperties\":false}}}";
        TextGenerationRequest request =
                new ObjectMapper().readValue(source, TextGenerationRequest.class);
        request.validatePortableRequest();
        String atBound = "{\"x\":0.1000000000000000001}";
        assertEquals(atBound, request.extractStructuredAnswer(atBound));
        assertThrows(
                IllegalArgumentException.class,
                () -> request.extractStructuredAnswer("{\"x\":0.1000000000000000002}"));
    }
}
