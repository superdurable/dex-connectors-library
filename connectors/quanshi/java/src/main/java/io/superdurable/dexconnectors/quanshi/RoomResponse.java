// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.quanshi;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Supplier;

final class RoomResponse {
    private static final JsonFactory JSON = new JsonFactory();

    private RoomResponse() {}

    static IOException invalid() {
        return new IOException("Invalid Quanshi resource");
    }

    static <T extends Record> T document(byte[] body, Supplier<T> make) throws IOException {
        try (JsonParser parser = JSON.createParser(new String(body, StandardCharsets.UTF_8))) {
            parser.nextToken();
            T result = make.get();
            result.read(parser);
            if (parser.nextToken() != null) throw invalid();
            return result;
        }
    }

    abstract static class Record {
        final void read(JsonParser p) throws IOException {
            if (p.currentToken() == JsonToken.VALUE_NULL) return;
            if (p.currentToken() != JsonToken.START_OBJECT) throw invalid();
            while (p.nextToken() != JsonToken.END_OBJECT) {
                if (p.currentToken() != JsonToken.FIELD_NAME) throw invalid();
                String field =
                        p.currentName()
                                .replace('ſ', 's')
                                .replace('K', 'k')
                                .toLowerCase(Locale.ROOT);
                p.nextToken();
                readField(p, field);
            }
        }

        abstract void readField(JsonParser p, String name) throws IOException;
    }

    private static <T extends Record> T member(JsonParser p, T value, Supplier<T> make)
            throws IOException {
        if (value == null) value = make.get();
        value.read(p);
        return value;
    }

    private static <T extends Record> List<T> array(
            JsonParser p, List<T> previous, Supplier<T> make) throws IOException {
        if (p.currentToken() == JsonToken.VALUE_NULL) return Collections.emptyList();
        if (p.currentToken() != JsonToken.START_ARRAY) throw invalid();
        List<T> values = new ArrayList<>();
        while (p.nextToken() != JsonToken.END_ARRAY)
            values.add(
                    member(
                            p,
                            previous != null && values.size() < previous.size()
                                    ? previous.get(values.size())
                                    : null,
                            make));
        return values;
    }

    private static String text(JsonParser p) throws IOException {
        if (p.currentToken() != JsonToken.VALUE_STRING) throw invalid();
        return p.getText();
    }

    private static long integer(JsonParser p) throws IOException {
        if (p.currentToken() != JsonToken.VALUE_NUMBER_INT) throw invalid();
        return p.getLongValue();
    }

    static final class TokenEnvelope extends Record {
        Long code;
        Token data;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "code":
                    code = nil ? null : integer(p);
                    break;
                case "data":
                    data = nil ? null : member(p, data, Token::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Token extends Record {
        String token = "";
        long userId;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "token":
                    if (!nil) token = text(p);
                    break;
                case "userid":
                    if (!nil) userId = integer(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class RoomEnvelope extends Record {
        Long status;
        Result result;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "status":
                    status = nil ? null : integer(p);
                    break;
                case "result":
                    result = nil ? null : member(p, result, Result::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Result extends Record {
        List<Room> rooms;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "room":
                    rooms = nil ? null : array(p, rooms, Room::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Room extends Record {
        long id;
        String name = "";
        long capacity;
        Long status;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "roomid":
                    if (!nil) id = integer(p);
                    break;
                case "roomname":
                    if (!nil) name = text(p);
                    break;
                case "roomcapacity":
                    if (!nil) capacity = integer(p);
                    break;
                case "roomstatus":
                    status = nil ? null : integer(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }
}
