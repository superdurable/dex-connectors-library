// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mailgun;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.Pattern;

final class MailboxPages {
    static final Pattern DOMAIN =
            Pattern.compile("[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?");

    static String eventsPath(GetEventsInput input) {
        if (!DOMAIN.matcher(input.domain).matches() || input.limit < 0 || input.limit > 300)
            throw new IllegalArgumentException();
        return "/v3/"
                + input.domain
                + "/events"
                + (input.limit == 0 ? "" : "?limit=" + input.limit);
    }

    static String domainsPath(ListDomainsInput input) {
        if (input.skip < 0 || input.limit < 0 || input.limit > 1000)
            throw new IllegalArgumentException();
        StringJoiner query = new StringJoiner("&", "?", "").setEmptyValue("");
        if (input.limit > 0) query.add("limit=" + input.limit);
        if (input.skip > 0) query.add("skip=" + input.skip);
        return "/v4/domains" + query;
    }

    private interface ItemReader<T> {
        T read(JsonParser parser) throws IOException;
    }

    private static final class Page<T> {
        List<T> items;
        Long count;
    }

    static EventsOutput events(byte[] body) {
        return new EventsOutput(read(body, false, MailboxPages::event).items);
    }

    static DomainsOutput domains(byte[] body) {
        Page<Domain> page = read(body, true, MailboxPages::domain);
        return new DomainsOutput(page.items, page.count);
    }

    private static <T> Page<T> read(byte[] bytes, boolean counted, ItemReader<T> reader) {
        Page<T> page = new Page<>();
        try (JsonParser parser =
                MailgunClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            require(parser.nextToken() == JsonToken.START_OBJECT);
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = fieldName(parser.currentName());
                JsonToken token = parser.nextToken();
                if ("items".equals(key)) {
                    page.items = null;
                    if (token == JsonToken.VALUE_NULL) continue;
                    require(token == JsonToken.START_ARRAY);
                    page.items = new ArrayList<>();
                    while (parser.nextToken() != JsonToken.END_ARRAY)
                        page.items.add(reader.read(parser));
                } else if (counted && "total_count".equals(key)) {
                    require(token == JsonToken.VALUE_NULL || token == JsonToken.VALUE_NUMBER_INT);
                    page.count = token == JsonToken.VALUE_NULL ? null : parser.getLongValue();
                } else parser.skipChildren();
            }
            require(
                    parser.currentToken() == JsonToken.END_OBJECT
                            && parser.nextToken() == null
                            && page.items != null
                            && (!counted || page.count != null));
            return page;
        } catch (IOException invalid) {
            throw new IllegalArgumentException("Invalid Mailgun page", invalid);
        }
    }

    private static Domain domain(JsonParser parser) throws IOException {
        String name = "", state = "";
        if (parser.currentToken() != JsonToken.VALUE_NULL) {
            require(parser.currentToken() == JsonToken.START_OBJECT);
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = fieldName(parser.currentName());
                parser.nextToken();
                if ("name".equals(key)) name = string(parser, name);
                else if ("state".equals(key)) state = string(parser, state);
                else parser.skipChildren();
            }
        }
        return new Domain(name, state);
    }

    private static Event event(JsonParser parser) throws IOException {
        String id = "", event = "";
        double timestamp = 0;
        if (parser.currentToken() != JsonToken.VALUE_NULL) {
            require(parser.currentToken() == JsonToken.START_OBJECT);
            while (parser.nextToken() == JsonToken.FIELD_NAME) {
                String key = fieldName(parser.currentName());
                JsonToken token = parser.nextToken();
                if ("id".equals(key)) id = string(parser, id);
                else if ("event".equals(key)) event = string(parser, event);
                else if ("timestamp".equals(key) && token != JsonToken.VALUE_NULL) {
                    require(token.isNumeric());
                    timestamp = parser.getDoubleValue();
                    require(Double.isFinite(timestamp));
                } else parser.skipChildren();
            }
        }
        return new Event(id, event, timestamp);
    }

    static String fieldName(String name) {
        StringBuilder folded = new StringBuilder(name.length());
        for (int i = 0; i < name.length(); i++) {
            char c = name.charAt(i);
            folded.append(
                    c >= 'A' && c <= 'Z' ? (char) (c + 32) : c == 'ſ' ? 's' : c == 'K' ? 'k' : c);
        }
        return folded.toString();
    }

    static String string(JsonParser parser, String prior) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return prior;
        require(parser.currentToken() == JsonToken.VALUE_STRING);
        return parser.getText();
    }

    static void require(boolean valid) {
        if (!valid) throw new IllegalArgumentException("Invalid Mailgun response");
    }
}
