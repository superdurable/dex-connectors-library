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
        List<String> notes = new ArrayList<>();
        for (String keyword :
                Arrays.asList(
                        "format",
                        "maxItems",
                        "maxLength",
                        "maximum",
                        "minItems",
                        "minLength",
                        "minimum")) {
            if ("format".equals(keyword) && !movesFormat) continue;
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
            describeConstraints((ObjectNode) child, movesFormat);
        if (schema.has("items")) describeConstraints((ObjectNode) schema.get("items"), movesFormat);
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
