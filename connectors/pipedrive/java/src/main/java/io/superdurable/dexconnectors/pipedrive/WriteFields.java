// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;

import java.io.IOException;
import java.util.Map;
import java.util.regex.Pattern;

final class WriteFields {
    private static final Pattern STANDARD = Pattern.compile("[a-z][a-z0-9_]{0,63}");
    private static final Pattern CUSTOM = Pattern.compile("[0-9a-f]{40}");

    private WriteFields() {}

    static byte[] create(CreateObjectInput input) throws IOException {
        if (input == null) throw invalid();
        String name = "deals".equals(input.objectType) ? "title" : "name";
        JsonNode value = input.fields.get(name);
        if (value == null
                || !value.isTextual()
                || value.textValue()
                        .codePoints()
                        .allMatch(
                                ch ->
                                        Character.isSpaceChar(ch)
                                                || (ch >= '\t' && ch <= '\r')
                                                || ch == 0x85)) throw invalid();
        return PipedriveClient.JSON.writeValueAsBytes(body(input.fields, input.customFields));
    }

    static byte[] update(UpdateObjectInput input) throws IOException {
        if (input == null || (input.fields.isEmpty() && input.customFields.isEmpty()))
            throw invalid();
        return PipedriveClient.JSON.writeValueAsBytes(body(input.fields, input.customFields));
    }

    static ObjectNode body(Map<String, JsonNode> fields, Map<String, JsonNode> custom)
            throws IOException {
        if (fields.size() + custom.size() > 100) throw invalid();
        ObjectNode body = PipedriveClient.JSON.createObjectNode();
        for (Map.Entry<String, JsonNode> field : fields.entrySet()) {
            String name = field.getKey();
            if (name == null
                    || !STANDARD.matcher(name).matches()
                    || "id".equals(name)
                    || "custom_fields".equals(name)) throw invalid();
            body.set(name, validate(field.getValue()));
        }
        if (!custom.isEmpty()) {
            ObjectNode customFields = body.putObject("custom_fields");
            for (Map.Entry<String, JsonNode> field : custom.entrySet()) {
                if (field.getKey() == null || !CUSTOM.matcher(field.getKey()).matches())
                    throw invalid();
                customFields.set(field.getKey(), validate(field.getValue()));
            }
        }
        return body;
    }

    private static JsonNode validate(JsonNode value) throws IOException {
        if (value == null) value = PipedriveClient.JSON.getNodeFactory().nullNode();
        if (value.isMissingNode()
                || value.isPojo()
                || PipedriveClient.JSON.writeValueAsBytes(value).length > 65536) throw invalid();
        return value;
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("Invalid Pipedrive field values");
    }
}
