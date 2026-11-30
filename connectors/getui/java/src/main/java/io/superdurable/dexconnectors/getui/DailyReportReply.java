// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import com.fasterxml.jackson.core.*;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;

final class DailyReportReply {
    private static final String[] COUNTERS = {
        "request_num", "msg_num", "target_num", "receive_num", "display_num", "click_num"
    };
    Long code;
    private final Map<String, Map<String, Long>> days = new HashMap<>();

    static DailyReportReply read(byte[] bytes) throws IOException {
        DailyReportReply report = new DailyReportReply();
        envelope(
                bytes,
                (parser, name) -> {
                    switch (key(name)) {
                        case "code":
                            report.code = integer(parser);
                            break;
                        case "data":
                            if (parser.currentToken() == JsonToken.VALUE_NULL) report.days.clear();
                            else
                                members(
                                        parser,
                                        (dayParser, day) -> report.days.put(day, day(dayParser)));
                            break;
                        default:
                            parser.skipChildren();
                    }
                });
        require(report.code != null);
        return report;
    }

    private static Map<String, Long> day(JsonParser parser) throws IOException {
        Map<String, Long> totals = new HashMap<>();
        members(
                parser,
                (entry, name) -> {
                    if (!"total".equals(key(name))) {
                        entry.skipChildren();
                        return;
                    }
                    members(
                            entry,
                            (value, counter) -> {
                                String field = key(counter);
                                if (Arrays.asList(COUNTERS).contains(field))
                                    totals.put(field, integer(value));
                                else value.skipChildren();
                            });
                });
        return totals;
    }

    GetDailyPushReportOutput totals(String date) {
        require(days.size() == 1 && days.containsKey(date));
        Map<String, Long> totals = days.get(date);
        long[] counts = new long[COUNTERS.length];
        for (int i = 0; i < COUNTERS.length; i++) {
            Long count = totals.get(COUNTERS[i]);
            require(count != null && count >= ("display_num".equals(COUNTERS[i]) ? -1 : 0));
            counts[i] = count;
        }
        return new GetDailyPushReportOutput(
                date, counts[0], counts[1], counts[2], counts[3], counts[4], counts[5]);
    }

    static Auth auth(byte[] bytes) throws IOException {
        Auth auth = new Auth();
        envelope(
                bytes,
                (parser, name) -> {
                    switch (key(name)) {
                        case "code":
                            auth.code = integer(parser);
                            break;
                        case "data":
                            members(
                                    parser,
                                    (value, label) -> {
                                        switch (key(label)) {
                                            case "token":
                                                auth.value = string(value, auth.value);
                                                break;
                                            case "expire_time":
                                                auth.expiry = string(value, auth.expiry);
                                                break;
                                            default:
                                                value.skipChildren();
                                        }
                                    });
                            break;
                        default:
                            parser.skipChildren();
                    }
                });
        require(auth.code != null);
        return auth;
    }

    static final class Auth {
        Long code;
        String value = "", expiry = "";

        DailyReportToken token(Instant now) {
            require(value.matches("[!-~]{1,1024}") && expiry.matches("[+-]?[0-9]+"));
            DailyReportToken token =
                    new DailyReportToken(value, Instant.ofEpochMilli(Long.parseLong(expiry)));
            require(token.validAt(now));
            return token;
        }
    }

    private interface MemberReader {
        void read(JsonParser parser, String name) throws IOException;
    }

    private static void envelope(byte[] bytes, MemberReader reader) throws IOException {
        try (JsonParser parser =
                GetuiClient.JSON
                        .getFactory()
                        .createParser(new String(bytes, StandardCharsets.UTF_8))) {
            require(parser.nextToken() == JsonToken.START_OBJECT);
            members(parser, reader);
            require(parser.nextToken() == null);
        }
    }

    private static void members(JsonParser parser, MemberReader reader) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return;
        require(parser.currentToken() == JsonToken.START_OBJECT);
        while (parser.nextToken() == JsonToken.FIELD_NAME) {
            String name = parser.currentName();
            parser.nextToken();
            reader.read(parser, name);
        }
        require(parser.currentToken() == JsonToken.END_OBJECT);
    }

    private static Long integer(JsonParser parser) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return null;
        require(parser.currentToken() == JsonToken.VALUE_NUMBER_INT);
        return parser.getLongValue();
    }

    private static String string(JsonParser parser, String previous) throws IOException {
        if (parser.currentToken() == JsonToken.VALUE_NULL) return previous;
        require(parser.currentToken() == JsonToken.VALUE_STRING);
        return parser.getText();
    }

    private static String key(String name) {
        StringBuilder folded = new StringBuilder(name.length());
        for (char c : name.toCharArray())
            folded.append(
                    c >= 'A' && c <= 'Z' ? (char) (c + 32) : c == 'ſ' ? 's' : c == 'K' ? 'k' : c);
        return folded.toString();
    }

    private static void require(boolean ok) {
        if (!ok) throw new IllegalArgumentException("Invalid Getui reply");
    }
}
