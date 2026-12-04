// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.udesk;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.function.Supplier;

final class TicketStatusResponse {
    private static final JsonFactory JSON = new JsonFactory();

    private TicketStatusResponse() {}

    static IOException invalid() {
        return new IOException("Invalid Udesk resource");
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
        Long code;
        List<ProviderStatus> statuses;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "code":
                    code = nil ? null : integer(p);
                    break;
                case "status":
                    statuses = nil ? null : array(p, statuses, ProviderStatus::new);
                    break;
                default:
                    p.skipChildren();
            }
        }
    }

    static final class ProviderStatus extends Record {
        Long id;
        String name = "", englishName = "", color = "";
        Boolean enabled;

        void readField(JsonParser p, String key) throws IOException {
            boolean nil = p.currentToken() == JsonToken.VALUE_NULL;
            switch (key) {
                case "status_id":
                    id = nil ? null : integer(p);
                    break;
                case "name":
                    if (!nil) name = text(p);
                    break;
                case "en_name":
                    if (!nil) englishName = text(p);
                    break;
                case "color":
                    if (!nil) color = text(p);
                    break;
                case "enable":
                    if (!nil
                            && p.currentToken() != JsonToken.VALUE_TRUE
                            && p.currentToken() != JsonToken.VALUE_FALSE) throw invalid();
                    enabled = nil ? null : p.getBooleanValue();
                    break;
                default:
                    p.skipChildren();
            }
        }
    }
}
