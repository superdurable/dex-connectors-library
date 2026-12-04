// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.llm;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import io.superdurable.dexconnectors.sdk.projectconfig.GoCompatibleJson;
import io.superdurable.dexconnectors.sdk.textgen.StructuredOutput;

import java.nio.charset.StandardCharsets;
import java.util.*;

final class SchemaConstraints {
    private SchemaConstraints() {}

    static void describeConstraints(ObjectNode schema, boolean movesFormat) {
        transformSchema(schema, movesFormat, false);
    }

    static void transformSchema(ObjectNode schema, boolean movesFormat, boolean removesTitle) {
        List<String> keywords =
                movesFormat
                        ? Arrays.asList(
                                "format",
                                "maxItems",
                                "maxLength",
                                "maximum",
                                "minItems",
                                "minLength",
                                "minimum")
                        : Arrays.asList(
                                "maxItems",
                                "maxLength",
                                "maximum",
                                "minItems",
                                "minLength",
                                "minimum");
        transformKeywords(schema, keywords, removesTitle);
    }

    static void transformKeywords(ObjectNode schema, List<String> keywords, boolean removesTitle) {
        if (removesTitle) schema.remove("title");
        List<String> notes = new ArrayList<>();
        for (String keyword : keywords) {
            JsonNode value = schema.remove(keyword);
            if (value != null)
                notes.add(
                        keyword
                                + ": "
                                + new String(
                                        GoCompatibleJson.encodeSchemaValue(value),
                                        StandardCharsets.UTF_8));
        }
        if (!notes.isEmpty()) {
            String description = schema.path("description").asText("");
            schema.put(
                    "description",
                    (description.isEmpty() ? "" : description + " ")
                            + "("
                            + String.join(", ", notes)
                            + ")");
        }
        for (JsonNode child : schema.path("properties"))
            transformKeywords((ObjectNode) child, keywords, removesTitle);
        if (schema.has("items"))
            transformKeywords((ObjectNode) schema.get("items"), keywords, removesTitle);
    }

    static String withJsonInstruction(String instructions, StructuredOutput output) {
        if (!instructions.isEmpty()) instructions += "\n\n";
        instructions +=
                "Respond with only one JSON object, without Markdown code fences, that"
                        + " matches the JSON Schema named \""
                        + output.name
                        + "\""
                        + (output.description.isEmpty() ? "" : " (" + output.description + ")")
                        + ":\n"
                        + new String(
                                GoCompatibleJson.encodeSchemaValue(output.schema),
                                StandardCharsets.UTF_8);
        return instructions;
    }
}
