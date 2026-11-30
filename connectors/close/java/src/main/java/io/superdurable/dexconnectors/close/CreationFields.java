// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;

final class CreationFields {
    private CreationFields() {}

    static byte[] createLead(CreateLeadInput input) {
        RecordFields fields = new RecordFields();
        fields.text("name", input.name, 255, false);
        fields.text("description", optional(input.description), 10000, true);
        return fields.encode();
    }

    static byte[] createContact(CreateContactInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("name", input.name, 1000, false);
        fields.text("title", optional(input.title), 1000, true);
        return fields.encode();
    }

    static byte[] createOpportunity(CreateOpportunityInput input) {
        RecordFields fields = parent(input.leadId);
        fields.nonnegativeInteger("value", input.valueCents);
        fields.id("status_id", optional(input.statusId), "stat_");
        if (optional(input.valuePeriod) != null)
            fields.text(
                    "value_period",
                    choice(input.valuePeriod, "one_time", "monthly", "annual"),
                    8,
                    false);
        return fields.encode();
    }

    static byte[] createTask(CreateTaskInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("_type", "lead", 4, false);
        fields.text("text", input.text, 10000, false);
        fields.id("assigned_to", optional(input.assignedTo), "user_");
        fields.date("date", optional(input.date));
        return fields.encode();
    }

    static byte[] createNote(CreateNoteInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("note", input.note, 100000, false);
        fields.text("title", optional(input.title), 1000, true);
        if (Boolean.TRUE.equals(input.pinned)) fields.flag("pinned", true);
        return fields.encode();
    }

    static byte[] logCall(LogCallInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("direction", choice(input.direction, "inbound", "outbound"), 8, false);
        if (input.durationSeconds < 0 || input.durationSeconds > 604800)
            throw new IllegalArgumentException("Invalid call duration");
        fields.nonnegativeInteger("duration", input.durationSeconds);
        if (optional(input.phone) != null) fields.text("phone", phone(input.phone), 16, false);
        fields.text("note", optional(input.note), 100000, true);
        return fields.encode();
    }

    static byte[] createSMS(CreateSMSInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("status", choice(input.status, "draft", "outbox"), 6, false);
        fields.text("text", input.text, 10000, false);
        fields.text("local_phone", phone(input.localPhone), 16, false);
        fields.text("remote_phone", phone(input.remotePhone), 16, false);
        return fields.encode();
    }

    static byte[] createEmail(CreateEmailInput input) {
        RecordFields fields = parent(input.leadId);
        fields.text("status", choice(input.status, "draft", "outbox"), 6, false);
        if (input.to.isEmpty()
                || input.to.size() > 50
                || !input.to.stream().allMatch(CreationFields::validAddress))
            throw new IllegalArgumentException("Invalid email recipients");
        if ((input.status.equals("outbox") || optional(input.sender) != null)
                && !validAddress(input.sender))
            throw new IllegalArgumentException("Invalid email sender");
        fields.text("sender", optional(input.sender), 320, false);
        fields.recipients(input.to);
        fields.text("subject", input.subject, 1000, false);
        fields.text("body_text", input.bodyText, 1048576, false);
        return fields.encode();
    }

    private static String optional(String value) {
        return value == null || value.isEmpty() ? null : value;
    }

    private static String choice(String value, String... allowed) {
        if (!Arrays.asList(allowed).contains(value))
            throw new IllegalArgumentException("Invalid Close choice");
        return value;
    }

    private static RecordFields parent(String id) {
        RecordFields fields = new RecordFields();
        fields.id("lead_id", id, "lead_");
        return fields;
    }

    private static String phone(String value) {
        if (!value.matches("\\+[1-9][0-9]{1,14}"))
            throw new IllegalArgumentException("Invalid E.164 number");
        return value;
    }

    private static boolean validAddress(String value) {
        if (value == null || value.getBytes(StandardCharsets.UTF_8).length > 320) return false;
        int at = value.indexOf('@');
        if (at < 1 || !mailboxAtom(value.substring(0, at))) return false;
        String domain = value.substring(at + 1);
        if (!domain.startsWith("[") || !domain.endsWith("]")) return mailboxAtom(domain);
        String literal = domain.substring(1, domain.length() - 1);
        if (literal.indexOf(':') < 0) return ipv4(literal);
        if (!literal.matches("[0-9A-Fa-f:.]+")) return false;
        if (literal.contains(".") && !ipv4(literal.substring(literal.lastIndexOf(':') + 1)))
            return false;
        try {
            InetAddress.getByName(literal);
            return true;
        } catch (UnknownHostException invalid) {
            return false;
        }
    }

    private static boolean ipv4(String literal) {
        String[] parts = literal.split("\\.", -1);
        if (parts.length != 4) return false;
        for (String part : parts)
            if (!part.matches("0|[1-9][0-9]{0,2}") || Integer.parseInt(part) > 255) return false;
        return true;
    }

    private static boolean mailboxAtom(String value) {
        return !value.isEmpty()
                && !value.startsWith(".")
                && !value.endsWith(".")
                && !value.contains("..")
                && value.chars()
                        .noneMatch(c -> c <= 32 || c == 127 || "()<>[]:;@\\\",\\".indexOf(c) >= 0);
    }
}
