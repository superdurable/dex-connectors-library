// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.basecamp;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class WriteAcknowledgement {
    private static final JsonFactory JSON = new JsonFactory();

    private WriteAcknowledgement() {}

    static boolean definiteRefusal(int status, byte[] body) {
        switch (status) {
            case 400:
            case 401:
            case 403:
            case 404:
            case 411:
            case 413:
            case 414:
            case 415:
            case 422:
                break;
            default:
                return false;
        }
        Map<String, String> fields = rawFields(body);
        if ("true".equals(fields.get("success"))) return false;
        for (String name : Arrays.asList("data", "result", "results"))
            if (present(fields.get(name))) return false;
        for (String name : Arrays.asList("code", "message", "error", "errors", "errorInfo")) {
            String raw = fields.get(name);
            if (present(raw) && !"\"\"".equals(raw)) return true;
        }
        return false;
    }

    static boolean contradictory(byte[] body) {
        Map<String, String> fields = rawFields(body);
        return "false".equals(fields.get("success"))
                || present(fields.get("error"))
                || present(fields.get("errors"));
    }

    private static Map<String, String> rawFields(byte[] body) {
        String wire = new String(body, StandardCharsets.UTF_8);
        Map<String, String> fields = new HashMap<>();
        try (JsonParser parser = JSON.createParser(wire)) {
            if (parser.nextToken() != JsonToken.START_OBJECT) return Collections.emptyMap();
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String name = parser.currentName();
                if (parser.nextToken() == null) return Collections.emptyMap();
                int begin = (int) parser.currentTokenLocation().getCharOffset();
                parser.skipChildren();
                parser.finishToken();
                fields.put(
                        name,
                        wire.substring(begin, (int) parser.currentLocation().getCharOffset()));
            }
            if (parser.currentToken() != JsonToken.END_OBJECT || parser.nextToken() != null)
                return Collections.emptyMap();
        } catch (IOException invalid) {
            return Collections.emptyMap();
        }
        return fields;
    }

    private static boolean present(String raw) {
        return raw != null && !raw.equals("null") && !raw.equals("[]") && !raw.equals("{}");
    }
}
