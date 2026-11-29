// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend Inboxes queries. */
public final class InboxesModels {
    private InboxesModels() {}

    /** Resend fields for GetInboxInput. */
    public static final class GetInboxInput {
        /** ID is the inbox ID or email address. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetInboxInput from its wire fields. */
        @JsonCreator
        public GetInboxInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for Inbox. */
    public static final class Inbox {
        /** ID is the inbox ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the internal display name. */
        @JsonProperty("name")
        public final String name;

        /** EmailAddress is the inbox address. */
        @JsonProperty("email_address")
        public final String emailAddress;

        /** DomainID is the sending domain ID. */
        @JsonProperty("domain_id")
        public final String domainId;

        /** ReceivingAddress is the optional forwarding destination. */
        @JsonProperty("receiving_address")
        public final String receivingAddress;

        /** FromName is the recipient-visible sender name. */
        @JsonProperty("from_name")
        public final String fromName;

        /** Unread counts unread threads in the inbox folder. */
        @JsonProperty("unread")
        public final long unread;

        /** Drafts counts unsent drafts. */
        @JsonProperty("drafts")
        public final long drafts;

        /** LastReceived is the newest received email timestamp. */
        @JsonProperty("last_received")
        public final String lastReceived;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** UpdatedAt is the update timestamp. */
        @JsonProperty("updated_at")
        public final String updatedAt;

        /** Construct Inbox from its wire fields. */
        @JsonCreator
        public Inbox(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("email_address") String emailAddress,
                @JsonProperty("domain_id") String domainId,
                @JsonProperty("receiving_address") String receivingAddress,
                @JsonProperty("from_name") String fromName,
                @JsonProperty("unread") long unread,
                @JsonProperty("drafts") long drafts,
                @JsonProperty("last_received") String lastReceived,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("updated_at") String updatedAt) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.emailAddress = emailAddress == null ? "" : emailAddress;
            this.domainId = domainId == null ? "" : domainId;
            this.receivingAddress = receivingAddress == null ? "" : receivingAddress;
            this.fromName = fromName == null ? "" : fromName;
            this.unread = unread;
            this.drafts = drafts;
            this.lastReceived = lastReceived == null ? "" : lastReceived;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.updatedAt = updatedAt == null ? "" : updatedAt;
        }
    }

    /** Resend fields for ListInboxesInput. */
    public static final class ListInboxesInput {
        /** Limit is the page size from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive inbox ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListInboxesInput from its wire fields. */
        @JsonCreator
        public ListInboxesInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for InboxPage. */
    public static final class InboxPage {
        /** Data contains safe inbox metadata. */
        @JsonProperty("data")
        public final List<Inbox> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct InboxPage from its wire fields. */
        @JsonCreator
        public InboxPage(
                @JsonProperty("data") List<Inbox> data, @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetInboxThreadInput. */
    public static final class GetInboxThreadInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** ThreadID is the thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** Construct GetInboxThreadInput from its wire fields. */
        @JsonCreator
        public GetInboxThreadInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
        }
    }

    /** Resend fields for InboxThreadReference. */
    public static final class InboxThreadReference {
        /** ID is the thread ID. */
        @JsonProperty("id")
        public final String id;

        /** Folder is the thread folder after a change. */
        @JsonProperty("folder")
        public final String folder;

        /** Read reports whether all messages are read after a change. */
        @JsonProperty("read")
        public final boolean read;

        /** Construct InboxThreadReference from its wire fields. */
        @JsonCreator
        public InboxThreadReference(
                @JsonProperty("id") String id,
                @JsonProperty("folder") String folder,
                @JsonProperty("read") boolean read) {
            this.id = id == null ? "" : id;
            this.folder = folder == null ? "" : folder;
            this.read = read;
        }
    }

    /** Resend fields for ListInboxLabelsInput. */
    public static final class ListInboxLabelsInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Construct ListInboxLabelsInput from its wire fields. */
        @JsonCreator
        public ListInboxLabelsInput(@JsonProperty("inboxId") String inboxId) {
            this.inboxId = inboxId == null ? "" : inboxId;
        }
    }

    /** Resend fields for InboxLabel. */
    public static final class InboxLabel {
        /** ID is the label ID. */
        @JsonProperty("id")
        public final String id;

        /** Name is the label name. */
        @JsonProperty("name")
        public final String name;

        /** Color is the uppercase #RRGGBB color. */
        @JsonProperty("color")
        public final String color;

        /** CreatedAt is the creation timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Construct InboxLabel from its wire fields. */
        @JsonCreator
        public InboxLabel(
                @JsonProperty("id") String id,
                @JsonProperty("name") String name,
                @JsonProperty("color") String color,
                @JsonProperty("created_at") String createdAt) {
            this.id = id == null ? "" : id;
            this.name = name == null ? "" : name;
            this.color = color == null ? "" : color;
            this.createdAt = createdAt == null ? "" : createdAt;
        }
    }

    /** Resend fields for InboxLabelList. */
    public static final class InboxLabelList {
        /** Data contains the labels. */
        @JsonProperty("data")
        public final List<InboxLabel> data;

        /** Construct InboxLabelList from its wire fields. */
        @JsonCreator
        public InboxLabelList(@JsonProperty("data") List<InboxLabel> data) {
            this.data = data == null ? Collections.emptyList() : data;
        }
    }

    /** Resend fields for GetInboxAgentInput. */
    public static final class GetInboxAgentInput {
        /** InboxID is the inbox ID or email address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Construct GetInboxAgentInput from its wire fields. */
        @JsonCreator
        public GetInboxAgentInput(@JsonProperty("inboxId") String inboxId) {
            this.inboxId = inboxId == null ? "" : inboxId;
        }
    }

    /** Resend fields for InboxAgentSettings. */
    public static final class InboxAgentSettings {
        /**
         * Tone is concise_professional, concise_casual, expanded_professional, or expanded_casual.
         */
        @JsonProperty("tone")
        public final String tone;

        /** Actions contains enabled provider action names. */
        @JsonProperty("actions")
        public final List<String> actions;

        /** Construct InboxAgentSettings from its wire fields. */
        @JsonCreator
        public InboxAgentSettings(
                @JsonProperty("tone") String tone, @JsonProperty("actions") List<String> actions) {
            this.tone = tone == null ? "" : tone;
            this.actions = actions == null ? Collections.emptyList() : actions;
        }
    }
}
