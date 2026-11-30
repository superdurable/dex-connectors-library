// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

final class WriteEnvelope {
    private final Map<String, String> fields;

    private WriteEnvelope(Map<String, String> fields) {
        this.fields = fields;
    }

    // Go compares raw JSON values, including whitespace inside empty arrays and objects.
    static WriteEnvelope parse(byte[] body) throws IOException {
        String source = new String(body, StandardCharsets.UTF_8);
        Map<String, String> fields = new HashMap<>();
        try (JsonParser parser = CloseClient.JSON.getFactory().createParser(source)) {
            if (parser.nextToken() != JsonToken.START_OBJECT) return null;
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                JsonToken token = parser.nextToken();
                int start = (int) parser.currentTokenLocation().getCharOffset();
                if (token == JsonToken.VALUE_STRING) parser.finishToken();
                else parser.skipChildren();
                fields.put(
                        name,
                        source.substring(start, (int) parser.currentLocation().getCharOffset()));
            }
            if (parser.currentToken() != JsonToken.END_OBJECT || parser.nextToken() != null)
                return null;
        }
        return new WriteEnvelope(fields);
    }

    boolean contradictsSuccess() {
        return hasValue("error") || hasValue("errors") || "false".equals(fields.get("success"));
    }

    boolean confirmsRefusal() {
        if ("true".equals(fields.get("success"))
                || hasValue("data")
                || hasValue("result")
                || hasValue("results")) return false;
        for (String name : new String[] {"code", "message", "error", "errors", "errorInfo"})
            if (hasValue(name) && !"\"\"".equals(fields.get(name))) return true;
        return false;
    }

    private boolean hasValue(String name) {
        String raw = fields.get(name);
        return raw != null && !"null".equals(raw) && !"[]".equals(raw) && !"{}".equals(raw);
    }
}
