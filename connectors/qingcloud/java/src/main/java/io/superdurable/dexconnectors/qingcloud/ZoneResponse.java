// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.qingcloud;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Supplier;

final class ZoneResponse {
    private static final JsonFactory JSON = new JsonFactory();

    private ZoneResponse() {}

    static IOException invalid() {
        return new IOException("Invalid QingCloud resource");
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

    static final class Envelope extends Record {
        Long code, totalCount;
        String action = "";
        List<Row> zones = Collections.emptyList();

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "action":
                    if (!nil) action = text(p);
                    break;
                case "ret_code":
                    code = nil ? null : integer(p);
                    break;
                case "total_count":
                    totalCount = nil ? null : integer(p);
                    break;
                case "zone_set":
                    zones = array(p, zones, Row::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class Row extends Record {
        String zoneId = "", status = "";

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "zone_id":
                    if (!nil) zoneId = text(p);
                    break;
                case "status":
                    if (!nil) status = text(p);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }
}
