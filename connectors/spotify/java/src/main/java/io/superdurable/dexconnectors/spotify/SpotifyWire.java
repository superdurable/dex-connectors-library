// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.spotify;

import com.fasterxml.jackson.core.*;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import com.fasterxml.jackson.databind.util.TokenBuffer;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class SpotifyWire {
    private static final JsonNodeFactory NODES = JsonNodeFactory.instance;
    private static final Map<String, Map<String, String>> SCHEMAS = new HashMap<>();

    static {
        shape("links", "spotify:string");
        shape("owner", "id:string");
        String attribution = "id:string name:string uri:string external_urls:links ";
        shape("artist", attribution + "genres:[]string");
        shape(
                "album",
                attribution
                        + "release_date:string release_date_precision:string artists:[]artist"
                        + " total_tracks:int");
        shape(
                "track",
                attribution
                        + "type:string artists:[]artist album:?album duration_ms:int explicit:bool"
                        + " is_playable:?bool is_local:bool disc_number:int track_number:int");
        shape(
                "playlist",
                "id:string name:string description:string owner:owner external_urls:links"
                    + " snapshot_id:string public:?bool");
        shape("playlistItem", "added_at:?time added_by:?owner is_local:bool item:?track");
        shape("playlistItems", "limit:int offset:int total:int next:?string items:[]playlistItem");
        for (String resource : Arrays.asList("track", "album", "artist", "playlist"))
            shape(resource + "Page", "limit:int offset:int total:int items:[]" + resource);
    }

    private SpotifyWire() {}

    private static void shape(String name, String fields) {
        Map<String, String> schema = new HashMap<>();
        for (String field : fields.split(" ")) {
            String[] parts = field.split(":");
            schema.put(parts[0], parts[1]);
        }
        SCHEMAS.put(name, schema);
    }

    static ObjectNode decode(byte[] body, String shape, String wrapper) throws IOException {
        try (JsonParser parser =
                SpotifyClient.JSON
                        .getFactory()
                        .createParser(new String(body, StandardCharsets.UTF_8))) {
            parser.nextToken();
            ObjectNode result;
            if (wrapper == null) result = object(parser, shape, NODES.objectNode());
            else {
                require(parser.currentToken() == JsonToken.START_OBJECT);
                TokenBuffer page = null;
                try {
                    while (parser.nextToken() == JsonToken.FIELD_NAME) {
                        String field = fold(parser.currentName());
                        parser.nextToken();
                        if (field.equals(wrapper)) {
                            if (page != null) page.close();
                            page = new TokenBuffer(parser);
                            page.copyCurrentStructure(parser);
                        } else parser.skipChildren();
                    }
                    require(page != null && parser.currentToken() == JsonToken.END_OBJECT);
                    try (JsonParser input = page.asParser()) {
                        input.nextToken();
                        result = object(input, shape, NODES.objectNode());
                    }
                } finally {
                    if (page != null) page.close();
                }
            }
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
            case "time":
                require(token == JsonToken.VALUE_STRING);
                return NODES.textNode(SpotifyReports.timestamp(parser.getText()));
            case "string":
                require(token == JsonToken.VALUE_STRING);
                return NODES.textNode(cleanString(parser.getText()));
            case "bool":
                require(token == JsonToken.VALUE_TRUE || token == JsonToken.VALUE_FALSE);
                return NODES.booleanNode(parser.getBooleanValue());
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
        if (!valid) throw new IllegalArgumentException("Invalid Spotify metadata");
    }
}
