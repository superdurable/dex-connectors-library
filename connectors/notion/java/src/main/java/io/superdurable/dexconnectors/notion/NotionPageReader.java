// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.databind.JsonNode;
import java.math.BigDecimal;
import java.math.MathContext;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;
import static io.superdurable.dexconnectors.notion.NotionRecords.*;

final class NotionPageReader {
    private NotionPageReader() {}

    static NotionPage decode(JsonNode raw) {
        JsonNode page = object(raw);
        if (!"page".equals(text(page, "object"))) throw new IllegalArgumentException("Expected Notion page");
        String pageId = id(text(page, "id"));
        Map<String, NotionPageProperty> properties = new LinkedHashMap<>();
        String title = null;
        for (Map.Entry<String, JsonNode> entry : orderedFields(object(page.path("properties"))).entrySet()) {
            JsonNode property = object(entry.getValue());
            validateProperty(property);
            NotionPageProperty value = decodeProperty(property, true);
            properties.put(entry.getKey(), value);
            if (title == null && "title".equals(value.type)) title = value.plainText;
        }
        return new NotionPage(pageId, text(page, "url"), empty(title), parent(page.path("parent")),
                text(page, "created_time"), text(page, "last_edited_time"), bool(page, "in_trash"),
                bool(page, "is_archived"), properties);
    }

    private static NotionPageProperty decodeProperty(JsonNode raw, boolean canNest) {
        String type = text(raw, "type");
        Projection value = new Projection();
        switch (type) {
            case "title":
            case "rich_text":
                value.plainText = value.text = plainText(raw.path(type));
                break;
            case "number":
                value.number(raw.path(type));
                break;
            case "checkbox":
                value.checkbox(raw.path(type));
                break;
            case "select":
            case "status":
                value.plainText = value.option = text(object(raw.path(type)), "name");
                break;
            case "multi_select":
                value.options = fields(raw.path(type), "name");
                value.plainText = String.join(", ", value.options);
                break;
            case "date":
                value.date(raw.path(type));
                break;
            case "url":
                value.plainText = value.url = text(raw, type);
                break;
            case "email":
                value.plainText = value.email = text(raw, type);
                break;
            case "phone_number":
                value.plainText = value.phoneNumber = text(raw, type);
                break;
            case "people":
                value.people(array(raw.path(type)));
                break;
            case "created_by":
            case "last_edited_by":
                if (!isAbsent(raw.path(type))) value.people(Collections.singletonList(raw.path(type)));
                break;
            case "relation":
                value.pageIds = fields(raw.path(type), "id");
                value.plainText = String.join(", ", value.pageIds);
                value.truncated = bool(raw, "has_more");
                break;
            case "formula":
            case "rollup":
                value.computed(raw.path(type), "formula".equals(type), canNest);
                break;
            case "created_time":
            case "last_edited_time":
                value.plainText = text(raw, type);
                value.date = new DateRange(value.plainText, "", "");
                break;
            case "files":
                value.plainText = String.join(", ", fields(raw.path(type), "name"));
                break;
            case "unique_id":
                value.uniqueId(raw.path(type));
                break;
            case "verification":
                value.plainText = text(object(raw.path(type)), "state");
                break;
            default:
                break;
        }
        return new NotionPageProperty(text(raw, "id"), type, value.plainText, value.truncated, value.text,
                value.number, value.checkbox, value.option, value.options, value.date, value.url, value.email,
                value.phoneNumber, value.userIds, value.pageIds);
    }

    private static List<String> fields(JsonNode raw, String field) {
        List<String> values = new ArrayList<>();
        for (JsonNode item : array(raw)) values.add(text(object(item), field));
        return values;
    }

    private static String formatNumber(double value) {
        if (value == 0) return Double.doubleToRawLongBits(value) < 0 ? "-0" : "0";
        BigDecimal exact = new BigDecimal(value);
        // Match Go's shortest round-tripping decimal without an exponent.
        for (int digits = 1; digits <= 17; digits++) {
            BigDecimal rounded = exact.round(new MathContext(digits, RoundingMode.HALF_EVEN));
            if (rounded.doubleValue() == value) return rounded.stripTrailingZeros().toPlainString();
        }
        return BigDecimal.valueOf(value).stripTrailingZeros().toPlainString();
    }

    private static final class Projection {
        String plainText = "";
        boolean truncated;
        String text;
        Double number;
        Boolean checkbox;
        String option;
        List<String> options;
        DateRange date;
        String url;
        String email;
        String phoneNumber;
        List<String> userIds;
        List<String> pageIds;

        void number(JsonNode value) {
            if (!isAbsent(value)) {
                number = value.doubleValue();
                plainText = formatNumber(number);
            }
        }

        void checkbox(JsonNode value) {
            if (!isAbsent(value)) {
                checkbox = value.booleanValue();
                plainText = checkbox.toString();
            }
        }

        void date(JsonNode raw) {
            JsonNode value = object(raw);
            String start = text(value, "start");
            if (start.isEmpty()) return;
            String end = text(value, "end");
            date = new DateRange(start, end, text(value, "time_zone"));
            plainText = end.isEmpty() ? start : start + "/" + end;
        }

        void people(Iterable<JsonNode> users) {
            userIds = new ArrayList<>();
            StringJoiner labels = new StringJoiner(", ");
            for (JsonNode raw : users) {
                JsonNode user = object(raw);
                String userId = text(user, "id");
                userIds.add(userId);
                String name = text(user, "name");
                labels.add(name.isEmpty() ? userId : name);
            }
            plainText = labels.toString();
        }

        void computed(JsonNode raw, boolean formula, boolean canNest) {
            JsonNode value = object(raw);
            switch (text(value, "type")) {
                case "number":
                    number(value.path("number"));
                    break;
                case "date":
                    date(value.path("date"));
                    break;
                case "boolean":
                    if (formula) checkbox(value.path("boolean"));
                    break;
                case "string":
                    if (formula) plainText = text = text(value, "string");
                    break;
                case "array":
                    if (!formula && canNest) rollupArray(value.path("array"));
                    break;
                default:
                    break;
            }
        }

        private void rollupArray(JsonNode raw) {
            JsonNode array = array(raw);
            truncated = array.size() > 25;
            StringJoiner labels = new StringJoiner(", ");
            for (int index = 0; index < Math.min(array.size(), 25); index++) {
                String display = decodeProperty(object(array.get(index)), false).plainText;
                if (!display.isEmpty()) labels.add(display);
            }
            plainText = labels.toString();
        }

        void uniqueId(JsonNode raw) {
            JsonNode value = object(raw);
            JsonNode sequence = value.path("number");
            if (isAbsent(sequence)) return;
            long ordinal = sequence.longValue();
            number = (double) ordinal;
            String prefix = text(value, "prefix");
            plainText = text = prefix.isEmpty() ? Long.toString(ordinal) : prefix + "-" + ordinal;
        }
    }
}
