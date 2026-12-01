// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.databind.JsonNode;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class TicketRecords {
    static final String ZERO_TIME = "0001-01-01T00:00:00Z";
    static final Ticket EMPTY =
            new Ticket(
                    0, "", "", false, 0, 0, 0, "", 0, 0, 0, 0, 0, null, false, false, ZERO_TIME,
                    ZERO_TIME, null, null);
    static final TicketConversation EMPTY_CONVERSATION =
            new TicketConversation(0, 0, 0, 0, false, false, "", false, ZERO_TIME);
    private static final int MAX_TEXT = 16 << 10;
    private static final Pattern TIMESTAMP =
            Pattern.compile(
                    "([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{1,2}:[0-9]{2}:[0-9]{2})(?:[.,]([0-9]+))?(Z|[+-][0-9]{2}:[0-9]{2})");
    private static final DateTimeFormatter UTC =
            new DateTimeFormatterBuilder().appendInstant(-1).toFormatter();

    private TicketRecords() {}

    static Ticket ticket(JsonNode row, long expectedId, boolean summary) {
        require(row != null && row.isObject());
        long id = number(row, "id");
        long status = number(row, "status");
        require(id > 0 && status > 0 && (expectedId == 0 || id == expectedId));
        String description = text(row, "description_text");
        String bounded = summary ? "" : truncate(description);
        return new Ticket(
                id,
                text(row, "subject"),
                bounded,
                !summary && !bounded.equals(description),
                status,
                number(row, "priority"),
                number(row, "source"),
                text(row, "type"),
                number(row, "requester_id"),
                number(row, "responder_id"),
                number(row, "group_id"),
                number(row, "company_id"),
                number(row, "product_id"),
                strings(row, "tags"),
                bool(row, "is_escalated"),
                bool(row, "spam"),
                time(text(row, "created_at")),
                time(text(row, "updated_at")),
                optionalTime(text(row, "due_by")),
                optionalTime(text(row, "fr_due_by")));
    }

    static TicketRequester requester(JsonNode row, long expectedId) {
        JsonNode node = row.path("requester");
        if (absent(node)) return null;
        require(node.isObject());
        long id = number(node, "id");
        String name = text(node, "name");
        String email = text(node, "email");
        if (id <= 0) return null;
        require(id == expectedId);
        return new TicketRequester(id, name, email);
    }

    static List<TicketConversation> conversations(JsonNode page, int limit) {
        if (page.isNull()) return Collections.emptyList();
        require(page.isArray() && page.size() <= limit);
        List<TicketConversation> conversations = new ArrayList<>();
        for (JsonNode row : page) conversations.add(conversation(row));
        conversations.sort(
                Comparator.comparing((TicketConversation item) -> parseTime(item.createdAt))
                        .thenComparingLong(item -> item.id));
        return conversations;
    }

    static TicketConversation conversation(JsonNode row) {
        require(row != null && row.isObject());
        long id = number(row, "id");
        require(id > 0);
        String body = text(row, "body_text");
        String bounded = truncate(body);
        return new TicketConversation(
                id,
                number(row, "ticket_id"),
                number(row, "user_id"),
                number(row, "source"),
                bool(row, "private"),
                bool(row, "incoming"),
                bounded,
                !bounded.equals(body),
                time(text(row, "created_at")));
    }

    static Set<Long> contactIds(JsonNode contacts, String email) {
        Set<Long> ids = new HashSet<>();
        if (contacts.isNull()) return ids;
        require(contacts.isArray());
        for (JsonNode contact : contacts) {
            require(contact.isObject() && number(contact, "id") > 0);
            text(contact, "name");
            if (TicketFilters.equalFold(text(contact, "email"), email))
                ids.add(number(contact, "id"));
        }
        return ids;
    }

    static SearchTicketsOutput searchPage(JsonNode body, int page, Set<Long> requesterIds) {
        require(body != null && body.isObject() && !absent(body.path("total")));
        long total = number(body, "total");
        JsonNode results = body.path("results");
        require(total >= 0 && results.isArray() && results.size() <= 30);
        List<Ticket> tickets = new ArrayList<>();
        for (JsonNode row : results) {
            Ticket ticket = ticket(row, 0, true);
            if (requesterIds == null || requesterIds.contains(ticket.requesterId))
                tickets.add(ticket);
        }
        return new SearchTicketsOutput(
                tickets, total, page < 10 && page * 30L < total ? page + 1 : 0);
    }

    static long number(JsonNode node, String name) {
        JsonNode value = node.path(name);
        if (absent(value)) return 0;
        require(value.isIntegralNumber() && value.canConvertToLong());
        return value.longValue();
    }

    private static String text(JsonNode node, String name) {
        JsonNode value = node.path(name);
        if (absent(value)) return "";
        require(value.isTextual());
        return value.textValue();
    }

    static boolean bool(JsonNode node, String name) {
        JsonNode value = node.path(name);
        if (absent(value)) return false;
        require(value.isBoolean());
        return value.booleanValue();
    }

    private static List<String> strings(JsonNode node, String name) {
        JsonNode value = node.path(name);
        if (absent(value)) return Collections.emptyList();
        require(value.isArray());
        List<String> list = new ArrayList<>();
        for (JsonNode entry : value) {
            require(entry.isNull() || entry.isTextual());
            list.add(entry.isNull() ? "" : entry.textValue());
        }
        return list;
    }

    private static boolean absent(JsonNode node) {
        return node.isMissingNode() || node.isNull();
    }

    private static String optionalTime(String value) {
        return value.isEmpty() ? null : time(value);
    }

    private static String time(String value) {
        return UTC.format(parseTime(value));
    }

    static Instant parseTime(String value) {
        Matcher parts = TIMESTAMP.matcher(value);
        require(parts.matches());
        String localTime = parts.group(2);
        if (localTime.charAt(1) == ':') localTime = "0" + localTime;
        LocalDateTime local = LocalDateTime.parse(parts.group(1) + "T" + localTime);
        String fraction = parts.group(3);
        if (fraction != null)
            local = local.withNano(Integer.parseInt((fraction + "000000000").substring(0, 9)));
        String zone = parts.group(4);
        if ("Z".equals(zone)) return local.toInstant(ZoneOffset.UTC);
        int hours = Integer.parseInt(zone.substring(1, 3));
        int minutes = Integer.parseInt(zone.substring(4, 6));
        require(hours <= 24 && minutes <= 60);
        int offset = (hours * 60 + minutes) * 60 * (zone.charAt(0) == '-' ? -1 : 1);
        return local.toInstant(ZoneOffset.UTC).minusSeconds(offset);
    }

    private static String truncate(String value) {
        byte[] bytes = value.getBytes(StandardCharsets.UTF_8);
        if (bytes.length <= MAX_TEXT) return value;
        int end = MAX_TEXT;
        while ((bytes[end] & 0xc0) == 0x80) end--;
        return new String(bytes, 0, end, StandardCharsets.UTF_8);
    }

    private static void require(boolean condition) {
        if (!condition) throw new IllegalArgumentException("Invalid Freshdesk response");
    }
}
