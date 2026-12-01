// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;

final class PipedriveRecords {
    private PipedriveRecords() {}

    static CRMObject get(GetObjectInput input, JsonNode document) {
        CRMObject record = full(input.objectType, data(document));
        if (!input.objectId.equals(record.id)) throw malformed();
        return record;
    }

    static ObjectPage search(SearchObjectsInput input, JsonNode document) {
        JsonNode data = data(document);
        if (!data.isObject()) throw malformed();
        JsonNode items = data.path("items");
        List<CRMObject> records = new ArrayList<>();
        if (!items.isMissingNode() && !items.isNull()) {
            if (!items.isArray()) throw malformed();
            for (JsonNode entry : items) records.add(summary(input.objectType, entry.path("item")));
        }
        return new ObjectPage(input.objectType, records, nextCursor(document));
    }

    static ObjectPage list(ListObjectsInput input, JsonNode document) {
        JsonNode records = data(document);
        if (!records.isArray()) throw malformed();
        List<CRMObject> page = new ArrayList<>();
        for (JsonNode record : records) page.add(full(input.objectType, record));
        return new ObjectPage(input.objectType, page, nextCursor(document));
    }

    private static CRMObject full(String type, JsonNode record) {
        Map<String, JsonNode> fields = fields(record);
        JsonNode custom = fields.remove("custom_fields");
        Map<String, JsonNode> customFields =
                isAbsent(custom) ? Collections.emptyMap() : fields(custom);
        boolean deals = "deals".equals(type);
        return new CRMObject(
                type,
                requiredId(record),
                text(record.path(deals ? "title" : "name")),
                id(record.path("owner_id")),
                "organizations".equals(type) ? "" : id(record.path("org_id")),
                deals ? id(record.path("person_id")) : "",
                deals ? id(record.path("pipeline_id")) : "",
                deals ? id(record.path("stage_id")) : "",
                deals ? text(record.path("status")) : "",
                "persons".equals(type) ? emails(record.path("emails"), false) : null,
                ReadRequest.providerTime(text(record.path("add_time"))),
                ReadRequest.providerTime(text(record.path("update_time"))),
                false,
                fields,
                customFields);
    }

    private static CRMObject summary(String type, JsonNode record) {
        Map<String, JsonNode> fields = fields(record);
        boolean deals = "deals".equals(type);
        return new CRMObject(
                type,
                requiredId(record),
                text(record.path(deals ? "title" : "name")),
                linkedId(record.path("owner")),
                linkedId(record.path("organization")),
                linkedId(record.path("person")),
                "",
                linkedId(record.path("stage")),
                deals ? text(record.path("status")) : "",
                "persons".equals(type) ? emails(record.path("emails"), true) : null,
                "",
                "",
                true,
                fields,
                null);
    }

    private static JsonNode data(JsonNode document) {
        JsonNode success = document.path("success");
        JsonNode data = document.path("data");
        if (!document.isObject()
                || !success.isBoolean()
                || !success.booleanValue()
                || isAbsent(data)) throw malformed();
        JsonNode additional = document.path("additional_data");
        if (!isAbsent(additional) && !additional.isObject()) throw malformed();
        JsonNode cursor = additional.path("next_cursor");
        if (!isAbsent(cursor) && !cursor.isTextual()) throw malformed();
        return data;
    }

    private static String nextCursor(JsonNode document) {
        return ReadRequest.cursor(text(document.path("additional_data").path("next_cursor")));
    }

    private static Map<String, JsonNode> fields(JsonNode node) {
        if (!node.isObject()) throw malformed();
        Map<String, JsonNode> fields = new LinkedHashMap<>();
        node.fields().forEachRemaining(field -> fields.put(field.getKey(), field.getValue()));
        return fields;
    }

    private static String requiredId(JsonNode record) {
        String id = id(record.path("id"));
        if (id.isEmpty()) throw malformed();
        return id;
    }

    private static String linkedId(JsonNode node) {
        if (isAbsent(node)) return "";
        if (!node.isObject()) throw malformed();
        return id(node.path("id"));
    }

    private static String id(JsonNode node) {
        if (isAbsent(node)) return "";
        if (!(node.isIntegralNumber() || node.isTextual())) throw malformed();
        String value = ReadRequest.id(node.asText());
        try {
            Long.parseLong(value);
        } catch (NumberFormatException invalid) {
            throw malformed();
        }
        return value;
    }

    private static List<String> emails(JsonNode node, boolean partial) {
        if (!node.isArray()) return Collections.emptyList();
        List<String> primary = new ArrayList<>();
        List<String> others = new ArrayList<>();
        for (JsonNode entry : node) {
            if (entry.isNull()) {
                if (partial) primary.add("");
                continue;
            }
            if (partial) {
                if (!entry.isTextual()) return Collections.emptyList();
                primary.add(entry.textValue());
                continue;
            }
            if (!entry.isObject()) return Collections.emptyList();
            JsonNode value = entry.path("value");
            JsonNode marked = entry.path("primary");
            if ((!isAbsent(value) && !value.isTextual())
                    || (!isAbsent(marked) && !marked.isBoolean())) return Collections.emptyList();
            String address = text(value);
            if (!address.isEmpty()) (marked.asBoolean() ? primary : others).add(address);
        }
        primary.addAll(others);
        return primary;
    }

    private static boolean isAbsent(JsonNode node) {
        return node == null || node.isNull() || node.isMissingNode();
    }

    private static String text(JsonNode node) {
        return node.isTextual() ? node.textValue() : "";
    }

    private static IllegalArgumentException malformed() {
        return new IllegalArgumentException("Pipedrive returned malformed record data");
    }
}
