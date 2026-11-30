// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.databind.node.ObjectNode;

import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;

final class ReplacementFields {
    private final ObjectNode fields = CloseClient.JSON.createObjectNode();

    static ReplacementFields forLead(UpdateLeadInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("name", input.name, 255, false);
        result.text("description", input.description, 10000, true);
        return result;
    }

    static ReplacementFields forContact(UpdateContactInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("name", input.name, 1000, false);
        result.text("title", input.title, 1000, true);
        return result;
    }

    static ReplacementFields forOpportunity(UpdateOpportunityInput input) {
        ReplacementFields result = new ReplacementFields();
        result.cents("value", input.valueCents);
        result.id("status_id", input.statusId, "stat_");
        return result;
    }

    static ReplacementFields forTask(UpdateTaskInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("text", input.text, 10000, false);
        result.flag("is_complete", input.isComplete);
        result.date("date", input.date);
        result.id("assigned_to", input.assignedTo, "user_");
        return result;
    }

    static ReplacementFields forNote(UpdateNoteInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("note", input.note, 100000, false);
        result.text("title", input.title, 1000, true);
        result.flag("pinned", input.pinned);
        return result;
    }

    static ReplacementFields forCall(UpdateCallInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("note", input.note, 100000, true);
        result.id("outcome_id", input.outcomeId, "outcome_");
        return result;
    }

    static ReplacementFields forEmail(UpdateEmailDraftInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("subject", input.subject, 1000, false);
        result.text("body_text", input.bodyText, 1048576, false);
        return result;
    }

    static ReplacementFields forSMS(UpdateSMSDraftInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("text", input.text, 10000, false);
        return result;
    }

    static ReplacementFields forMeeting(UpdateMeetingInput input) {
        ReplacementFields result = new ReplacementFields();
        result.text("user_note_html", input.userNoteHTML, 100000, true);
        result.id("outcome_id", input.outcomeId, "outcome_");
        return result;
    }

    private void text(String key, String value, int maximum, boolean allowBlank) {
        if (value == null) return;
        if (value.getBytes(StandardCharsets.UTF_8).length > maximum
                || (!allowBlank && value.matches("(?U)\\s*")))
            throw new IllegalArgumentException("Invalid Close replacement text");
        fields.put(key, value);
    }

    private void id(String key, String value, String prefix) {
        if (value != null) fields.put(key, ReadPaths.identifier(value, prefix));
    }

    private void flag(String key, Boolean value) {
        if (value != null) fields.put(key, value);
    }

    private void cents(String key, Long value) {
        if (value == null) return;
        if (value < 0) throw new IllegalArgumentException("Negative Close opportunity amount");
        fields.put(key, value);
    }

    private void date(String key, String value) {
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

    byte[] encode() {
        if (fields.size() == 0) throw new IllegalArgumentException("Missing replacement fields");
        return fields.toString().getBytes(StandardCharsets.UTF_8);
    }
}
