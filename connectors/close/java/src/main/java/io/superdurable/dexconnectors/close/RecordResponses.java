// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.JsonNode;

import java.util.*;
import java.util.function.*;

final class RecordResponses {
    private RecordResponses() {}

    static <R, P> P page(
            JsonNode node, Function<JsonNode, R> decode, BiFunction<List<R>, Boolean, P> page) {
        Map<String, JsonNode> fields = fields(node);
        JsonNode data = fields.get("data");
        if (data == null || !data.isArray()) throw new IllegalArgumentException("Expected records");
        List<R> rows = new ArrayList<>();
        for (JsonNode entry : data) rows.add(decode.apply(entry));
        return page.apply(rows, flag(fields, "has_more"));
    }

    private static Map<String, JsonNode> fields(JsonNode node) {
        if (node == null || !node.isObject())
            throw new IllegalArgumentException("Expected an object");
        Map<String, JsonNode> fields = new HashMap<>();
        node.fields()
                .forEachRemaining(entry -> fields.put(foldField(entry.getKey()), entry.getValue()));
        return fields;
    }

    // Go JSON folds each field name with Unicode simple folding.
    private static String foldField(String name) {
        StringBuilder folded = new StringBuilder(name.length());
        for (int i = 0; i < name.length(); i++) {
            char c = name.charAt(i);
            folded.append(
                    c == 'ſ'
                            ? 's'
                            : c == 'K' ? 'k' : c >= 'A' && c <= 'Z' ? Character.toLowerCase(c) : c);
        }
        return folded.toString();
    }

    private static String string(JsonNode value) {
        if (value == null || value.isNull()) return "";
        if (!value.isTextual()) throw new IllegalArgumentException("Expected string");
        return value.textValue();
    }

    private static String text(Map<String, JsonNode> fields, String name) {
        return string(fields.get(name));
    }

    private static boolean flag(Map<String, JsonNode> fields, String name) {
        JsonNode value = fields.get(name);
        if (value == null || value.isNull()) return false;
        if (!value.isBoolean()) throw new IllegalArgumentException("Expected boolean");
        return value.booleanValue();
    }

    private static Long integer(Map<String, JsonNode> fields, String name) {
        JsonNode value = fields.get(name);
        if (value == null || value.isNull()) return null;
        if (!value.isIntegralNumber() || !value.canConvertToLong())
            throw new IllegalArgumentException("Expected integer");
        return value.longValue();
    }

    private static List<String> strings(Map<String, JsonNode> fields, String name) {
        JsonNode value = fields.get(name);
        if (value == null || value.isNull()) return Collections.emptyList();
        if (!value.isArray()) throw new IllegalArgumentException("Expected strings");
        List<String> result = new ArrayList<>();
        for (JsonNode item : value) result.add(string(item));
        return result;
    }

    static Lead leadDetail(JsonNode node) {
        Lead lead = lead(node);
        if (lead.id.isEmpty() || lead.name.isEmpty())
            throw new IllegalArgumentException("Incomplete Close lead");
        return lead;
    }

    static Lead lead(JsonNode node) {
        Map<String, JsonNode> row =
                node != null && node.isNull() ? Collections.emptyMap() : fields(node);
        String id = text(row, "id");
        String name = text(row, "name");
        return new Lead(id, name);
    }

    static Contact contact(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "cont_");
        String name = text(row, "name");
        String displayName = text(row, "display_name");
        if (name.isEmpty()) name = displayName;
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        return new Contact(id, name, leadId);
    }

    static Opportunity opportunity(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "oppo_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        Long valueCents = integer(row, "value");
        String statusId = ReadPaths.identifier(text(row, "status_id"), "stat_");
        if (valueCents != null && valueCents < 0)
            throw new IllegalArgumentException("Negative opportunity value");
        return new Opportunity(id, leadId, valueCents, statusId);
    }

    static Task task(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "task_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String text = text(row, "text");
        boolean isComplete = flag(row, "is_complete");
        return new Task(id, leadId, text, isComplete);
    }

    static Note note(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "acti_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String note = text(row, "note");
        String title = text(row, "title");
        boolean pinned = flag(row, "pinned");
        return new Note(id, leadId, note, title, pinned);
    }

    static CallActivity callActivity(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "acti_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String direction = text(row, "direction");
        String status = text(row, "status");
        Long durationSeconds = integer(row, "duration");
        String note = text(row, "note");
        return new CallActivity(id, leadId, direction, status, durationSeconds, note);
    }

    static EmailActivity emailActivity(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "acti_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String status = text(row, "status");
        String subject = text(row, "subject");
        String bodyText = text(row, "body_text");
        String sender = text(row, "sender");
        List<String> to = strings(row, "to");
        return new EmailActivity(id, leadId, status, subject, bodyText, sender, to);
    }

    static SMSActivity sMSActivity(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "acti_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String status = text(row, "status");
        String text = text(row, "text");
        String localPhone = text(row, "local_phone");
        String remotePhone = text(row, "remote_phone");
        return new SMSActivity(id, leadId, status, text, localPhone, remotePhone);
    }

    static MeetingActivity meetingActivity(JsonNode node) {
        Map<String, JsonNode> row = fields(node);
        String id = ReadPaths.identifier(text(row, "id"), "acti_");
        String leadId = ReadPaths.identifier(text(row, "lead_id"), "lead_");
        String title = text(row, "title");
        String status = text(row, "status");
        String startsAt = text(row, "starts_at");
        String endsAt = text(row, "ends_at");
        String userNoteHTML = text(row, "user_note_html");
        return new MeetingActivity(id, leadId, title, status, startsAt, endsAt, userNoteHTML);
    }
}
