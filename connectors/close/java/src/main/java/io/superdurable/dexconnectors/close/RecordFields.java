// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.node.ObjectNode;

import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;

final class RecordFields {
    private final ObjectNode fields = CloseClient.JSON.createObjectNode();

    static RecordFields forLead(UpdateLeadInput input) {
        RecordFields result = new RecordFields();
        result.text("name", input.name, 255, false);
        result.text("description", input.description, 10000, true);
        return result;
    }

    static RecordFields forContact(UpdateContactInput input) {
        RecordFields result = new RecordFields();
        result.text("name", input.name, 1000, false);
        result.text("title", input.title, 1000, true);
        return result;
    }

    static RecordFields forOpportunity(UpdateOpportunityInput input) {
        RecordFields result = new RecordFields();
        result.nonnegativeInteger("value", input.valueCents);
        result.id("status_id", input.statusId, "stat_");
        return result;
    }

    static RecordFields forTask(UpdateTaskInput input) {
        RecordFields result = new RecordFields();
        result.text("text", input.text, 10000, false);
        result.flag("is_complete", input.isComplete);
        result.date("date", input.date);
        result.id("assigned_to", input.assignedTo, "user_");
        return result;
    }

    static RecordFields forNote(UpdateNoteInput input) {
        RecordFields result = new RecordFields();
        result.text("note", input.note, 100000, false);
        result.text("title", input.title, 1000, true);
        result.flag("pinned", input.pinned);
        return result;
    }

    static RecordFields forCall(UpdateCallInput input) {
        RecordFields result = new RecordFields();
        result.text("note", input.note, 100000, true);
        result.id("outcome_id", input.outcomeId, "outcome_");
        return result;
    }

    static RecordFields forEmail(UpdateEmailDraftInput input) {
        RecordFields result = new RecordFields();
        result.text("subject", input.subject, 1000, false);
        result.text("body_text", input.bodyText, 1048576, false);
        return result;
    }

    static RecordFields forSMS(UpdateSMSDraftInput input) {
        RecordFields result = new RecordFields();
        result.text("text", input.text, 10000, false);
        return result;
    }

    static RecordFields forMeeting(UpdateMeetingInput input) {
        RecordFields result = new RecordFields();
        result.text("user_note_html", input.userNoteHTML, 100000, true);
        result.id("outcome_id", input.outcomeId, "outcome_");
        return result;
    }

    void text(String key, String value, int maximum, boolean allowBlank) {
        if (value == null) return;
        if (value.getBytes(StandardCharsets.UTF_8).length > maximum
                || (!allowBlank && value.matches("(?U)\\s*")))
            throw new IllegalArgumentException("Invalid Close text");
        fields.put(key, value);
    }

    void id(String key, String value, String prefix) {
        if (value != null) fields.put(key, ReadPaths.identifier(value, prefix));
    }

    void flag(String key, Boolean value) {
        if (value != null) fields.put(key, value);
    }

    void nonnegativeInteger(String key, Long value) {
        if (value == null) return;
        if (value < 0) throw new IllegalArgumentException("Negative Close integer");
        fields.put(key, value);
    }

    void date(String key, String value) {
        if (value == null) return;
        if (!value.isEmpty()) {
            if (!value.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}"))
                throw new IllegalArgumentException("Invalid Close date");
            try {
                LocalDate.parse(value);
            } catch (DateTimeParseException invalid) {
                throw new IllegalArgumentException("Invalid Close date", invalid);
            }
        }
        fields.put(key, value);
    }

    void recipients(java.util.List<String> addresses) {
        fields.set("to", CloseClient.JSON.valueToTree(addresses));
    }

    byte[] encode() {
        if (fields.size() == 0) throw new IllegalArgumentException("Missing replacement fields");
        return fields.toString().getBytes(StandardCharsets.UTF_8);
    }
}
