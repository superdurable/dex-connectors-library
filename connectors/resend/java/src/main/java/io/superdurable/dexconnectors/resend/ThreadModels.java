// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.escape;
import static io.superdurable.dexconnectors.resend.ResendClient.isBlank;

import com.fasterxml.jackson.annotation.*;
import com.fasterxml.jackson.databind.node.JsonNodeFactory;
import com.fasterxml.jackson.databind.node.ObjectNode;

import io.superdurable.dexconnectors.resend.InboxesModels.InboxLabel;

import java.util.List;

/** Inputs and acknowledgements for inbox thread updates. */
public final class ThreadModels {
    private ThreadModels() {}

    private static String threadPath(String inbox, String thread) {
        return isBlank(inbox) || isBlank(thread)
                ? null
                : "/inboxes/" + escape(inbox, false) + "/threads/" + escape(thread, false);
    }

    /** Wire fields for UpdateInboxThreadInput. */
    public static final class UpdateInboxThreadInput {
        /** Inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Resend thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** Optional flag marking the thread read or unread. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("read")
        public final Boolean read;

        /** Optional destination inbox, archive, spam or trash. */
        @JsonInclude(JsonInclude.Include.NON_NULL)
        @JsonProperty("folder")
        public final String folder;

        /** Restore UpdateInboxThreadInput from Dex wire fields. */
        @JsonCreator
        public UpdateInboxThreadInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("read") Boolean read,
                @JsonProperty("folder") String folder) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.read = read;
            this.folder = folder;
        }

        String path() {
            return threadPath(inboxId, threadId);
        }

        ObjectNode fields() {
            ObjectNode fields = JsonNodeFactory.instance.objectNode();
            if (read != null) fields.put("read", read);
            if (folder != null) {
                if (!("inbox".equals(folder)
                        || "archive".equals(folder)
                        || "spam".equals(folder)
                        || "trash".equals(folder)))
                    throw new IllegalArgumentException("invalid thread folder");
                fields.put("folder", folder);
            }
            if (fields.isEmpty()) throw new IllegalArgumentException("no thread settings selected");
            return fields;
        }
    }

    /** Wire fields for ChangeInboxThreadLabelsInput. */
    public static final class ChangeInboxThreadLabelsInput {
        /** Inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Resend thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /**
         * Ordered label IDs. For replacement, null and an empty list retain their wire meanings.
         */
        @JsonProperty("labels")
        public final List<String> labels;

        /** Restore ChangeInboxThreadLabelsInput from Dex wire fields. */
        @JsonCreator
        public ChangeInboxThreadLabelsInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("labels") List<String> labels) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.labels = labels;
        }

        String path() {
            String path = threadPath(inboxId, threadId);
            return path == null ? null : path + "/labels";
        }

        ObjectNode fields(int minimum, int maximum) {
            int count = labels == null ? 0 : labels.size();
            if (count < minimum
                    || count > maximum
                    || (labels != null && labels.stream().anyMatch(ResendClient::isBlank)))
                throw new IllegalArgumentException("invalid thread label IDs");
            ObjectNode fields = JsonNodeFactory.instance.objectNode();
            if (labels == null) {
                fields.putNull("labels");
            } else {
                com.fasterxml.jackson.databind.node.ArrayNode array = fields.putArray("labels");
                labels.forEach(array::add);
            }
            return fields;
        }
    }

    /** Wire fields for RemoveInboxThreadLabelInput. */
    public static final class RemoveInboxThreadLabelInput {
        /** Inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Resend thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** Resend label ID to remove. */
        @JsonProperty("labelId")
        public final String labelId;

        /** Restore RemoveInboxThreadLabelInput from Dex wire fields. */
        @JsonCreator
        public RemoveInboxThreadLabelInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("labelId") String labelId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.labelId = labelId == null ? "" : labelId;
        }

        String path() {
            String path = threadPath(inboxId, threadId);
            return path == null || isBlank(labelId)
                    ? null
                    : path + "/labels/" + escape(labelId, false);
        }
    }

    /** Wire fields for InboxThreadLabelList. */
    public static final class InboxThreadLabelList {
        /** Label records in provider order. */
        @JsonProperty("data")
        public final List<InboxLabel> data;

        /** Restore InboxThreadLabelList from Dex wire fields. */
        @JsonCreator
        public InboxThreadLabelList(@JsonProperty("data") List<InboxLabel> data) {
            this.data = data == null ? java.util.Collections.emptyList() : data;
        }
    }
}
