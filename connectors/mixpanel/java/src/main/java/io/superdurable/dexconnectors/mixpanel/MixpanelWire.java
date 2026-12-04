// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mixpanel;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class MixpanelWire {
    private MixpanelWire() {}

    static JsonNode read(String text) throws IOException {
        JsonNode root = MixpanelClient.JSON.readTree(text);
        if (root == null || root.isMissingNode()) throw new IOException();
        return root;
    }

    static JsonNode field(JsonNode row, String name) throws IOException {
        if (row == null || row.isNull()) return null;
        if (!row.isObject()) throw new IOException();
        JsonNode match = null;
        Iterator<Map.Entry<String, JsonNode>> fields = row.fields();
        while (fields.hasNext()) {
            Map.Entry<String, JsonNode> field = fields.next();
            if (name.equalsIgnoreCase(field.getKey())) match = field.getValue();
        }
        return match == null || match.isNull() ? null : match;
    }

    static long integer(JsonNode row, String key) throws IOException {
        JsonNode n = field(row, key);
        if (n == null) return 0;
        if (!n.isIntegralNumber() || !n.canConvertToLong()) throw new IOException();
        return n.longValue();
    }

    static String text(JsonNode row, String key) throws IOException {
        JsonNode n = field(row, key);
        if (n == null) return "";
        if (!n.isTextual()) throw new IOException();
        return n.textValue();
    }

    static String utf8(byte[] body) {
        return new String(body, StandardCharsets.UTF_8);
    }

    static String form(String value) {
        try {
            return java.net.URLEncoder.encode(value, "UTF-8")
                    .replace("*", "%2A")
                    .replace("%7E", "~");
        } catch (UnsupportedEncodingException e) {
            throw new AssertionError(e);
        }
    }

    static boolean blank(String s) {
        return s == null
                || s.codePoints()
                        .allMatch(c -> c == 0x85 || Character.isSpaceChar(c) || c >= 9 && c <= 13);
    }

    static final class ProfileRow {
        @JsonProperty("$distinct_id")
        @JsonDeserialize(using = IdentityReader.class)
        public String identity;
    }

    static final class ProfilePage {
        public String status;
        public List<ProfileRow> results;
    }

    // Jackson's tree model converts floating-point identities before their original spelling can be
    // read.
    static final class IdentityReader extends JsonDeserializer<String> {
        @Override
        public String deserialize(JsonParser parser, DeserializationContext context)
                throws IOException {
            if (parser.currentToken() == JsonToken.VALUE_STRING
                    || parser.currentToken().isNumeric()) return parser.getText();
            parser.skipChildren();
            return "";
        }
    }
}
