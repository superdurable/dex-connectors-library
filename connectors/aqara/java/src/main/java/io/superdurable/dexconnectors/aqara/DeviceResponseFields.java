// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.aqara;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class DeviceResponseFields {
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Map<String, Map<String, String>> SCHEMAS = new HashMap<>();

    static {
        shape(
                "device",
                "did:string parentdid:string positionid:string model:string modeltype:int"
                        + " state:?int firmwareversion:string devicename:string timezone:string");
        shape("result", "data:[]device totalcount:int");
        shape("envelope", "code:?int result:result");
    }

    private DeviceResponseFields() {}

    private static void shape(String name, String fields) {
        Map<String, String> schema = new HashMap<>();
        for (String field : fields.split(" ")) {
            String[] parts = field.split(":");
            schema.put(parts[0], parts[1]);
        }
        SCHEMAS.put(name, schema);
    }

    static ObjectNode decode(byte[] body) throws IOException {
        try (JsonParser parser =
                DeviceList.JSON
                        .getFactory()
                        .createParser(new String(body, StandardCharsets.UTF_8))) {
            parser.nextToken();
            ObjectNode result = object(parser, "envelope", NODES.objectNode());
            require(parser.nextToken() == null);
            return result;
        }
    }

    private static ObjectNode object(JsonParser parser, String shape, ObjectNode existing)
            throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return existing;
        require(parser.currentToken() == JsonToken.START_OBJECT);
        Map<String, String> schema = SCHEMAS.get(shape);
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String field = fold(parser.currentName()), kind = schema.get(field);
            parser.nextToken();
            if (kind == null) {
                parser.skipChildren();
                continue;
            }
            existing.set(field, value(parser, kind, existing.path(field)));
        }
        require(parser.currentToken() == JsonToken.END_OBJECT);
        return existing;
    }

    private static JsonNode value(JsonParser parser, String kind, JsonNode previous)
            throws IOException {
        JsonToken token = parser.currentToken();
        if (kind.startsWith("?"))
            return token == JsonToken.VALUE_NULL
                    ? NODES.nullNode()
                    : value(parser, kind.substring(1), previous);
        if (kind.startsWith("[]")) {
            if (token == JsonToken.VALUE_NULL) return NODES.nullNode();
            require(token == JsonToken.START_ARRAY);
            ArrayNode list = NODES.arrayNode();
            while (parser.nextToken() != JsonToken.END_ARRAY) {
                require(parser.currentToken() != null);
                list.add(value(parser, kind.substring(2), previous.path(list.size())));
            }
            return list;
        }
        if (token == JsonToken.VALUE_NULL) return previous;
        switch (kind) {
            case "string":
                require(token == JsonToken.VALUE_STRING);
                return NODES.textNode(cleanString(parser.getText()));
            case "int":
                require(token == JsonToken.VALUE_NUMBER_INT);
                return NODES.numberNode(parser.getLongValue());
            default:
                return object(
                        parser,
                        kind,
                        previous.isObject() ? (ObjectNode) previous : NODES.objectNode());
        }
    }

    private static String cleanString(String value) {
        StringBuilder text = new StringBuilder(value.length());
        value.codePoints()
                .forEach(c -> text.appendCodePoint(c >= 0xd800 && c <= 0xdfff ? 0xfffd : c));
        return text.toString();
    }

    private static String fold(String value) {
        StringBuilder key = new StringBuilder(value.length());
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            key.append(
                    c >= 'A' && c <= 'Z' ? (char) (c + 32) : c == 'ſ' ? 's' : c == 'K' ? 'k' : c);
        }
        return key.toString();
    }

    static void require(boolean valid) {
        if (!valid) throw new IllegalArgumentException("Invalid Aqara metadata");
    }
}
