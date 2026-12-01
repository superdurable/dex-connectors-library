// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttp;

import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeFormatterBuilder;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.regex.*;

final class ReadRequest {
    private static final Pattern ID = Pattern.compile("[1-9][0-9]{0,18}");
    private static final Pattern CURSOR = Pattern.compile("[A-Za-z0-9_+/.=-]{1,1000}");
    private static final Pattern CUSTOM_FIELD = Pattern.compile("[0-9a-f]{40}");
    private static final Pattern TIMESTAMP =
            Pattern.compile(
                    "([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{1,2}:[0-9]{2}:[0-9]{2})(?:[.,]([0-9]+))?(Z|[+-][0-9]{2}:[0-9]{2})");
    private static final DateTimeFormatter UTC =
            new DateTimeFormatterBuilder().appendInstant(-1).toFormatter();
    private static final Instant GO_ZERO_TIME = Instant.parse("0001-01-01T00:00:00Z");
    private static final Map<String, List<String>> FIELDS = searchableFields();

    private ReadRequest() {}

    static String get(GetObjectInput input) {
        return collection(input.objectType) + "/" + id(input.objectId);
    }

    static String search(SearchObjectsInput input) {
        String path = collection(input.objectType) + "/search";
        int trimmed = trimmedCodePoints(input.term);
        if (trimmed < (input.exactMatch ? 1 : 2)
                || input.term.codePointCount(0, input.term.length()) > 255)
            throw new IllegalArgumentException("Invalid Pipedrive search term");
        Map<String, List<String>> query = new TreeMap<>();
        put(query, "term", input.term);
        put(query, "fields", joined(input.fields, FIELDS.get(input.objectType)));
        if (input.exactMatch) put(query, "exact_match", "true");
        addId(
                query,
                "organization_id",
                input.organizationId,
                !"organizations".equals(input.objectType));
        addId(query, "person_id", input.personId, "deals".equals(input.objectType));
        addStatuses(query, input.statuses, "deals".equals(input.objectType), false);
        addPage(query, input.limit, input.cursor);
        return path + "?" + ProviderHttp.encodeQueryValues(query);
    }

    static String list(ListObjectsInput input) {
        String path = collection(input.objectType);
        Map<String, List<String>> query = new TreeMap<>();
        Instant since = filterTime(input.updatedSince);
        Instant until = filterTime(input.updatedUntil);
        if (since != null && until != null && !until.isAfter(since))
            throw new IllegalArgumentException("Pipedrive updatedUntil must follow updatedSince");
        if (since != null)
            put(query, "updated_since", UTC.format(since.truncatedTo(ChronoUnit.SECONDS)));
        if (until != null)
            put(query, "updated_until", UTC.format(until.truncatedTo(ChronoUnit.SECONDS)));
        boolean deals = "deals".equals(input.objectType);
        addId(query, "owner_id", input.ownerId, true);
        addId(query, "org_id", input.organizationId, !"organizations".equals(input.objectType));
        addId(query, "person_id", input.personId, deals);
        addId(query, "pipeline_id", input.pipelineId, deals);
        addId(query, "stage_id", input.stageId, deals);
        addStatuses(query, input.statuses, deals, true);
        String sort = input.sortBy.isEmpty() && since != null ? "update_time" : input.sortBy;
        if (!sort.isEmpty() && !Arrays.asList("id", "update_time", "add_time").contains(sort))
            throw new IllegalArgumentException("Invalid Pipedrive sort field");
        put(query, "sort_by", sort);
        if (!input.sortDirection.isEmpty()
                && !Arrays.asList("asc", "desc").contains(input.sortDirection))
            throw new IllegalArgumentException("Invalid Pipedrive sort direction");
        put(query, "sort_direction", input.sortDirection);
        if (input.customFieldKeys.size() > 15
                || input.customFieldKeys.stream()
                        .anyMatch(key -> key == null || !CUSTOM_FIELD.matcher(key).matches()))
            throw new IllegalArgumentException("Invalid Pipedrive custom field selection");
        put(query, "custom_fields", String.join(",", input.customFieldKeys));
        addPage(query, input.limit, input.cursor);
        return path + "?" + ProviderHttp.encodeQueryValues(query);
    }

    static String id(String value) {
        if (!ID.matcher(value).matches())
            throw new IllegalArgumentException("Invalid Pipedrive record ID");
        return value;
    }

    static String cursor(String value) {
        if (!value.isEmpty() && !CURSOR.matcher(value).matches())
            throw new IllegalArgumentException("Invalid Pipedrive cursor");
        return value;
    }

    static String providerTime(String value) {
        try {
            Instant parsed = filterTime(value);
            return parsed == null ? "" : UTC.format(parsed);
        } catch (IllegalArgumentException invalid) {
            return "";
        }
    }

    private static int trimmedCodePoints(String value) {
        int start = 0;
        int end = value.length();
        while (start < end && isProviderWhitespace(value.codePointAt(start)))
            start += Character.charCount(value.codePointAt(start));
        while (start < end && isProviderWhitespace(value.codePointBefore(end)))
            end -= Character.charCount(value.codePointBefore(end));
        return value.codePointCount(start, end);
    }

    private static boolean isProviderWhitespace(int character) {
        return Character.isSpaceChar(character)
                || (character >= '\t' && character <= '\r')
                || character == 0x85;
    }

    private static Instant filterTime(String value) {
        if (value.isEmpty()) return null;
        Matcher parts = TIMESTAMP.matcher(value);
        if (!parts.matches()) throw new IllegalArgumentException("Invalid Pipedrive timestamp");
        try {
            String time = parts.group(2);
            if (time.charAt(1) == ':') time = "0" + time;
            LocalDateTime local = LocalDateTime.parse(parts.group(1) + "T" + time);
            String fraction = parts.group(3);
            if (fraction != null)
                local = local.withNano(Integer.parseInt((fraction + "000000000").substring(0, 9)));
            String zone = parts.group(4);
            int offset = 0;
            if (!"Z".equals(zone)) {
                int hours = Integer.parseInt(zone.substring(1, 3));
                int minutes = Integer.parseInt(zone.substring(4, 6));
                if (hours > 24 || minutes > 60)
                    throw new IllegalArgumentException("Invalid Pipedrive offset");
                offset = (hours * 60 + minutes) * 60 * (zone.charAt(0) == '-' ? -1 : 1);
            }
            Instant instant = local.toInstant(ZoneOffset.UTC).minusSeconds(offset);
            return GO_ZERO_TIME.equals(instant) ? null : instant;
        } catch (DateTimeException invalid) {
            throw new IllegalArgumentException("Invalid Pipedrive timestamp");
        }
    }

    private static String collection(String type) {
        if (!FIELDS.containsKey(type))
            throw new IllegalArgumentException("Invalid Pipedrive object type");
        return "/api/v2/" + type;
    }

    private static Map<String, List<String>> searchableFields() {
        Map<String, List<String>> result = new HashMap<>();
        result.put("persons", Arrays.asList("name", "email", "phone", "notes", "custom_fields"));
        result.put("organizations", Arrays.asList("name", "address", "notes", "custom_fields"));
        result.put("deals", Arrays.asList("title", "notes", "custom_fields"));
        return result;
    }

    private static void addPage(Map<String, List<String>> query, int limit, String cursor) {
        if (limit < 0 || limit > 500)
            throw new IllegalArgumentException("Invalid Pipedrive page size");
        put(query, "limit", Integer.toString(limit == 0 ? 25 : limit));
        put(query, "cursor", cursor(cursor));
    }

    private static void addId(
            Map<String, List<String>> query, String name, String value, boolean supported) {
        if (value.isEmpty()) return;
        if (!supported) throw new IllegalArgumentException("Unsupported Pipedrive record filter");
        put(query, name, id(value));
    }

    private static void addStatuses(
            Map<String, List<String>> query,
            List<String> statuses,
            boolean deals,
            boolean allowsDeleted) {
        if (!statuses.isEmpty() && !deals)
            throw new IllegalArgumentException("Status filter requires deals");
        put(
                query,
                "status",
                joined(
                        statuses,
                        allowsDeleted
                                ? Arrays.asList("open", "won", "lost", "deleted")
                                : Arrays.asList("open", "won", "lost")));
    }

    private static String joined(List<String> values, List<String> allowed) {
        if (!allowed.containsAll(values))
            throw new IllegalArgumentException("Invalid Pipedrive filter");
        return String.join(",", new LinkedHashSet<>(values));
    }

    private static void put(Map<String, List<String>> query, String name, String value) {
        if (!value.isEmpty()) query.put(name, Collections.singletonList(value));
    }
}
