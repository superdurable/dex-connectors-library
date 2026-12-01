// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

final class DraftMessages {
    static final String PROPERTY_ID = "String {194d4363-ceb1-4554-8c26-1077f4961682} Name DexStepIdempotencyKey";
    static final String PROPERTIES = "id,isDraft,subject,toRecipients,ccRecipients,bccRecipients,internetMessageId,"
            + "conversationId,parentFolderId,createdDateTime,sentDateTime";

    private DraftMessages() {}

    static ObjectNode createMessage(SendMessageInput input, String marker) {
        ObjectNode payload = markerPayload(marker).put("subject", input.subject);
        payload.putObject("body").put("contentType", "text").put("content", input.text);
        writeRecipients(payload, "toRecipients", input.to);
        writeRecipients(payload, "ccRecipients", input.cc);
        writeRecipients(payload, "bccRecipients", input.bcc);
        writeRecipients(payload, "replyTo", input.replyTo);
        return payload;
    }

    static ObjectNode markerPayload(String marker) {
        ObjectNode payload = MessageResults.JSON.createObjectNode();
        payload.putArray("singleValueExtendedProperties").addObject().put("id", PROPERTY_ID).put("value", marker);
        return payload;
    }

    static void validate(SendMessageInput input) {
        if (input == null || input.to.isEmpty()) throw new IllegalArgumentException("At least one recipient is required");
        if ((long) input.to.size() + input.cc.size() + input.bcc.size() > 500)
            throw new IllegalArgumentException("Outlook Mail allows up to 500 To, Cc, and Bcc recipients");
        for (List<String> field : Arrays.asList(input.to, input.cc, input.bcc, input.replyTo)) {
            if (field.stream().anyMatch(address -> address == null || address.indexOf('\r') >= 0
                    || address.indexOf('\n') >= 0 || !MessageRequests.isBareAddress(address)))
                throw new IllegalArgumentException("Outlook Mail recipients must be bare email addresses");
        }
        if (MessageRequests.strip(input.subject).isEmpty() || input.subject.codePointCount(0, input.subject.length()) > 255
                || input.subject.codePoints().anyMatch(character -> character < 32 || character == 127
                        || character >= 0xd800 && character <= 0xdfff)) {
            throw new IllegalArgumentException("An Outlook Mail subject must be one line of at most 255 characters");
        }
        validateText(input.text);
    }

    static void validateText(String text) {
        if (MessageRequests.strip(text).isEmpty() || text.getBytes(StandardCharsets.UTF_8).length > 512 << 10
                || text.codePoints().anyMatch(character -> character >= 0xd800 && character <= 0xdfff)) {
            throw new IllegalArgumentException("Outlook Mail text must contain one to 512 KiB of UTF-8");
        }
    }

    static Draft read(byte[] response) throws IOException {
        return draft(MessageResults.document(response));
    }

    static Draft bestMatch(byte[] response) throws IOException {
        Draft best = null;
        int count = 0;
        for (JsonNode item : MessageResults.list(MessageResults.document(response).path("value"), true)) {
            if (count++ == 10) break;
            Draft candidate = draft(item);
            if (best == null || candidate.precedes(best)) best = candidate;
        }
        return best;
    }

    private static Draft draft(JsonNode entry) throws IOException {
        MessageSummary summary = MessageResults.summary(entry);
        List<String> recipients = new ArrayList<>();
        for (String field : Arrays.asList("toRecipients", "ccRecipients", "bccRecipients")) {
            for (JsonNode recipient : MessageResults.list(entry.path(field), false)) {
                EmailAddress address = MessageResults.address(recipient);
                if (address != null) recipients.add(address.address);
            }
        }
        String timestamp = MessageResults.timestamp(entry.path("createdDateTime"));
        return new Draft(summary, MessageResults.text(entry.path("subject")), recipients,
                timestamp.isEmpty() ? null : Instant.parse(timestamp));
    }

    private static void writeRecipients(ObjectNode payload, String field, List<String> recipients) {
        if (recipients.isEmpty()) return;
        ArrayNode values = payload.putArray(field);
        for (String address : recipients) values.addObject().putObject("emailAddress").put("name", "").put("address", address);
    }

    static final class Draft {
        final String id;
        final boolean isDraft;
        final List<String> recipients;
        private final String internetMessageId;
        private final String conversationId;
        private final String subject;
        private final Instant createdAt;

        private Draft(MessageSummary summary, String subject, List<String> recipients, Instant createdAt) {
            this.id = summary.id;
            this.isDraft = summary.isDraft;
            this.internetMessageId = summary.internetMessageId;
            this.conversationId = summary.conversationId;
            this.subject = subject;
            this.recipients = recipients;
            this.createdAt = createdAt;
        }

        SentMessage result(String marker, boolean wasAlreadySent) {
            return new SentMessage(id, internetMessageId, conversationId, subject, recipients, marker, wasAlreadySent);
        }

        boolean precedes(Draft other) {
            if (isDraft != other.isDraft) return !isDraft;
            if (createdAt == null) return false;
            if (other.createdAt == null) return true;
            int order = createdAt.compareTo(other.createdAt);
            return order == 0 ? id.compareTo(other.id) < 0 : order < 0;
        }
    }
}
