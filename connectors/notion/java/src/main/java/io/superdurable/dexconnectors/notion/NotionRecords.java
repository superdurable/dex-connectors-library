// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.MissingNode;
import java.net.URI;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

final class NotionRecords {
    private static final Pattern WHITE_SPACE = Pattern.compile("^\\s+|\\s+$", Pattern.UNICODE_CHARACTER_CLASS);
    private static final Pattern COMPACT_ID = Pattern.compile("[a-fA-F0-9]{32}");
    private static final Pattern DASHED_ID = Pattern.compile("[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}");
    private static final Pattern TRAILING_ID = Pattern.compile("([a-fA-F0-9]{32})$");
    private static final Pattern DOMAIN = Pattern.compile("(?:[^.]+\\.)*notion\\.(?:so|com|site)");

    private NotionRecords() {}

    static String empty(String value) {
        return value == null ? "" : value;
    }

    static String trim(String value) {
        return WHITE_SPACE.matcher(empty(value)).replaceAll("");
    }

    static String cursor(String value) {
        String cursor = trim(value);
        if (!cursor.isEmpty() && !cursor.matches("[!-~]{1,1024}"))
            throw new IllegalArgumentException("Notion cursor is invalid");
        return cursor;
    }

    static boolean validPropertyName(String value) {
        return value != null && !value.isEmpty() && trim(value).equals(value)
                && value.codePointCount(0, value.length()) <= 256;
    }

    static String dateText(String value) {
        String date = trim(value);
        String validation = date.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}") ? date + "T00:00:00Z" : date;
        Rfc3339NanoTimestamp.fromWire(validation);
        return date;
    }

    static String id(String value) {
        String text = trim(value);
        if (text.getBytes(StandardCharsets.UTF_8).length > 2048)
            throw new IllegalArgumentException("Notion ID exceeds the input bound");
        if (text.regionMatches(true, 0, "https://", 0, 8)) {
            URI url = URI.create(text);
            String host = url.getHost();
            if (host != null && DOMAIN.matcher(host.toLowerCase(Locale.ROOT)).matches()) {
                String path = url.getPath().replaceFirst("/+$", "");
                String segment = path.substring(path.lastIndexOf('/') + 1);
                if (DASHED_ID.matcher(segment).matches()) return segment.toLowerCase(Locale.ROOT);
                Matcher trailing = TRAILING_ID.matcher(segment.replace("-", ""));
                if (trailing.find()) return canonicalId(trailing.group(1));
            }
            throw new IllegalArgumentException("Notion link has no matching ID");
        }
        return canonicalId(text);
    }

    private static String canonicalId(String text) {
        if (DASHED_ID.matcher(text).matches()) return text.toLowerCase(Locale.ROOT);
        if (!COMPACT_ID.matcher(text).matches()) throw new IllegalArgumentException("Invalid Notion object ID");
        String lower = text.toLowerCase(Locale.ROOT);
        return lower.substring(0, 8) + "-" + lower.substring(8, 12) + "-" + lower.substring(12, 16)
                + "-" + lower.substring(16, 20) + "-" + lower.substring(20);
    }

    static NotionParent parent(JsonNode value) {
        JsonNode parent = object(value);
        String type = text(parent, "type");
        String dataSourceId = text(parent, "data_source_id");
        String databaseId = text(parent, "database_id");
        String pageId = text(parent, "page_id");
        String blockId = text(parent, "block_id");
        switch (type) {
            case "data_source_id": return new NotionParent(type, canonicalOrRaw(dataSourceId), canonicalOrRaw(databaseId));
            case "database_id": return new NotionParent(type, canonicalOrRaw(databaseId), "");
            case "page_id": return new NotionParent(type, canonicalOrRaw(pageId), "");
            case "block_id": return new NotionParent(type, canonicalOrRaw(blockId), "");
            default: return new NotionParent(type, "", "");
        }
    }

    private static String canonicalOrRaw(String value) {
        String candidate = trim(value);
        if (!DASHED_ID.matcher(candidate).matches() && !COMPACT_ID.matcher(candidate).matches()) return value;
        return canonicalId(candidate);
    }

    static String pageTitle(JsonNode value) {
        JsonNode properties = object(value);
        TreeMap<String, JsonNode> ordered = orderedFields(properties);
        String title = null;
        for (JsonNode raw : ordered.values()) {
            JsonNode property = object(raw);
            validateProperty(property);
            if (title == null && "title".equals(text(property, "type"))) title = plainText(property.path("title"));
        }
        return empty(title);
    }

    static TreeMap<String, JsonNode> orderedFields(JsonNode object) {
        TreeMap<String, JsonNode> fields = new TreeMap<>();
        object.fields().forEachRemaining(entry -> fields.put(entry.getKey(), entry.getValue()));
        return fields;
    }

    static void validateProperty(JsonNode property) {
        for (String name : new String[]{"id", "type", "url", "email", "phone_number", "created_time", "last_edited_time"})
            text(property, name);
        plainText(property.path("title"));
        plainText(property.path("rich_text"));
        number(property.path("number"));
        bool(property, "checkbox");
        bool(property, "has_more");
        text(object(property.path("select")), "name");
        text(object(property.path("status")), "name");
        date(property.path("date"));
        for (String name : new String[]{"multi_select", "files"})
            for (JsonNode item : array(property.path(name))) text(object(item), "name");
        for (JsonNode item : array(property.path("people"))) user(item);
        for (JsonNode item : array(property.path("relation"))) text(object(item), "id");
        user(property.path("created_by"));
        user(property.path("last_edited_by"));
        JsonNode formula = object(property.path("formula"));
        text(formula, "type");
        text(formula, "string");
        number(formula.path("number"));
        bool(formula, "boolean");
        date(formula.path("date"));
        JsonNode rollup = object(property.path("rollup"));
        text(rollup, "type");
        number(rollup.path("number"));
        date(rollup.path("date"));
        for (JsonNode value : array(rollup.path("array"))) validateProperty(object(value));
        JsonNode uniqueId = object(property.path("unique_id"));
        text(uniqueId, "prefix");
        JsonNode uniqueNumber = uniqueId.path("number");
        if (!isAbsent(uniqueNumber) && (!uniqueNumber.isIntegralNumber() || !uniqueNumber.canConvertToLong()))
            throw new IllegalArgumentException("Expected Notion unique ID number");
        text(object(property.path("verification")), "state");
    }

    private static void date(JsonNode value) {
        JsonNode date = object(value);
        text(date, "start");
        text(date, "end");
        text(date, "time_zone");
    }

    private static void user(JsonNode value) {
        JsonNode user = object(value);
        text(user, "id");
        text(user, "name");
    }

    private static void number(JsonNode value) {
        if (!isAbsent(value) && (!value.isNumber() || !Double.isFinite(value.doubleValue())))
            throw new IllegalArgumentException("Expected finite Notion number");
    }

    static String plainText(JsonNode fragments) {
        StringBuilder result = new StringBuilder();
        for (JsonNode fragment : array(fragments)) result.append(text(object(fragment), "plain_text"));
        return result.toString();
    }

    static JsonNode object(JsonNode value) {
        if (isAbsent(value)) return MissingNode.getInstance();
        if (!value.isObject()) throw new IllegalArgumentException("Expected Notion object");
        return value;
    }

    static JsonNode array(JsonNode value) {
        if (isAbsent(value)) return MissingNode.getInstance();
        if (!value.isArray()) throw new IllegalArgumentException("Expected Notion array");
        return value;
    }

    static String text(JsonNode parent, String key) {
        JsonNode value = parent.path(key);
        if (isAbsent(value)) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Expected Notion string");
        return value.textValue();
    }

    static boolean bool(JsonNode parent, String key) {
        JsonNode value = parent.path(key);
        if (isAbsent(value)) return false;
        if (!value.isBoolean()) throw new IllegalArgumentException("Expected Notion boolean");
        return value.booleanValue();
    }

    static boolean isAbsent(JsonNode value) {
        return value == null || value.isNull() || value.isMissingNode();
    }
}
