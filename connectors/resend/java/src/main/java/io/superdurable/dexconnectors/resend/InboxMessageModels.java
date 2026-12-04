// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Inputs and results for Resend InboxMessage queries. */
public final class InboxMessageModels {
    private InboxMessageModels() {}

    /** Selects one page of thread metadata. */
    public static final class ListInboxThreadsInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Folders filters by inbox, archive, spam, sent, or trash. */
        @JsonProperty("folders")
        public final List<String> folders;

        /** Labels filters by up to 50 label IDs. */
        @JsonProperty("labels")
        public final List<String> labels;

        /** Read filters by all-read or at-least-one-unread. */
        @JsonProperty("read")
        public final Boolean read;

        /** Limit is the page size, from 1 through 100. */
        @JsonProperty("limit")
        public final long limit;

        /** After is an exclusive thread ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Before is an exclusive thread ID cursor. */
        @JsonProperty("before")
        public final String before;

        /** Construct ListInboxThreadsInput from its wire fields. */
        @JsonCreator
        public ListInboxThreadsInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("folders") List<String> folders,
                @JsonProperty("labels") List<String> labels,
                @JsonProperty("read") Boolean read,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after,
                @JsonProperty("before") String before) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.folders = folders == null ? Collections.emptyList() : folders;
            this.labels = labels == null ? Collections.emptyList() : labels;
            this.read = read;
            this.limit = limit;
            this.after = after == null ? "" : after;
            this.before = before == null ? "" : before;
        }
    }

    /** Searches thread metadata. */
    public static final class SearchInboxThreadsInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Folders filters by inbox, archive, spam, sent, or trash. */
        @JsonProperty("folders")
        public final List<String> folders;

        /** Labels filters by label IDs. */
        @JsonProperty("labels")
        public final List<String> labels;

        /** Read filters by all-read or at-least-one-unread. */
        @JsonProperty("read")
        public final Boolean read;

        /** Limit is the page size. */
        @JsonProperty("limit")
        public final long limit;

        /** After is an exclusive thread ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Before is an exclusive thread ID cursor. */
        @JsonProperty("before")
        public final String before;

        /** Query searches subject, body, senders, recipients, and attachment names. */
        @JsonProperty("query")
        public final String query;

        /** From matches one or more senders. */
        @JsonProperty("from")
        public final List<String> from;

        /** To matches one or more recipients. */
        @JsonProperty("to")
        public final List<String> to;

        /** Cc matches one or more CC recipients. */
        @JsonProperty("cc")
        public final List<String> cc;

        /** Bcc matches one or more BCC recipients. */
        @JsonProperty("bcc")
        public final List<String> bcc;

        /** HasAttachment filters by attachment presence. */
        @JsonProperty("hasAttachment")
        public final Boolean hasAttachment;

        /** StartDate is the inclusive date or ISO 8601 timestamp. */
        @JsonProperty("startDate")
        public final String startDate;

        /** EndDate is the inclusive date or ISO 8601 timestamp. */
        @JsonProperty("endDate")
        public final String endDate;

        /** Construct SearchInboxThreadsInput from its wire fields. */
        @JsonCreator
        public SearchInboxThreadsInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("folders") List<String> folders,
                @JsonProperty("labels") List<String> labels,
                @JsonProperty("read") Boolean read,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after,
                @JsonProperty("before") String before,
                @JsonProperty("query") String query,
                @JsonProperty("from") List<String> from,
                @JsonProperty("to") List<String> to,
                @JsonProperty("cc") List<String> cc,
                @JsonProperty("bcc") List<String> bcc,
                @JsonProperty("hasAttachment") Boolean hasAttachment,
                @JsonProperty("startDate") String startDate,
                @JsonProperty("endDate") String endDate) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.folders = folders == null ? Collections.emptyList() : folders;
            this.labels = labels == null ? Collections.emptyList() : labels;
            this.read = read;
            this.limit = limit;
            this.after = after == null ? "" : after;
            this.before = before == null ? "" : before;
            this.query = query == null ? "" : query;
            this.from = from == null ? Collections.emptyList() : from;
            this.to = to == null ? Collections.emptyList() : to;
            this.cc = cc == null ? Collections.emptyList() : cc;
            this.bcc = bcc == null ? Collections.emptyList() : bcc;
            this.hasAttachment = hasAttachment;
            this.startDate = startDate == null ? "" : startDate;
            this.endDate = endDate == null ? "" : endDate;
        }
    }

    /** Selects a page of thread email metadata. */
    public static final class ListInboxThreadEmailsInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** ThreadID is the thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** Limit is the page size, from 1 through 100. */
        @JsonProperty("limit")
        public final long limit;

        /** After is an exclusive email ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Before is an exclusive email ID cursor. */
        @JsonProperty("before")
        public final String before;

        /** Construct ListInboxThreadEmailsInput from its wire fields. */
        @JsonCreator
        public ListInboxThreadEmailsInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after,
                @JsonProperty("before") String before) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.limit = limit;
            this.after = after == null ? "" : after;
            this.before = before == null ? "" : before;
        }
    }

    /** Identifies one email within a thread. */
    public static final class GetInboxThreadEmailInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** ThreadID is the thread ID. */
        @JsonProperty("threadId")
        public final String threadId;

        /** EmailID is the email ID. */
        @JsonProperty("emailId")
        public final String emailId;

        /** Construct GetInboxThreadEmailInput from its wire fields. */
        @JsonCreator
        public GetInboxThreadEmailInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("emailId") String emailId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.emailId = emailId == null ? "" : emailId;
        }
    }

    /** Selects a page of unsent drafts. */
    public static final class ListInboxDraftsInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** Limit is the page size from 1 to 100. */
        @JsonProperty("limit")
        public final long limit;

        /** After is an exclusive draft ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Before is an exclusive draft ID cursor. */
        @JsonProperty("before")
        public final String before;

        /** Construct ListInboxDraftsInput from its wire fields. */
        @JsonCreator
        public ListInboxDraftsInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after,
                @JsonProperty("before") String before) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.limit = limit;
            this.after = after == null ? "" : after;
            this.before = before == null ? "" : before;
        }
    }

    /** Identifies one unsent draft. */
    public static final class GetInboxDraftInput {
        /** InboxID is the inbox ID or address. */
        @JsonProperty("inboxId")
        public final String inboxId;

        /** DraftID is the draft ID. */
        @JsonProperty("draftId")
        public final String draftId;

        /** Construct GetInboxDraftInput from its wire fields. */
        @JsonCreator
        public GetInboxDraftInput(
                @JsonProperty("inboxId") String inboxId, @JsonProperty("draftId") String draftId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.draftId = draftId == null ? "" : draftId;
        }
    }

    /** Is safe thread metadata without message bodies. */
    public static final class InboxThread {
        /** ID is the thread ID. */
        @JsonProperty("id")
        public final String id;

        /** Subject is the latest subject. */
        @JsonProperty("subject")
        public final String subject;

        /** Folder is inbox, archive, spam, sent, or trash. */
        @JsonProperty("folder")
        public final String folder;

        /** Read reports whether all messages are read. */
        @JsonProperty("read")
        public final boolean read;

        /** EmailCount counts messages. */
        @JsonProperty("email_count")
        public final long emailCount;

        /** HasAttachment reports an attachment on the latest message. */
        @JsonProperty("has_attachment")
        public final boolean hasAttachment;

        /** HasDraft reports an unsent draft. */
        @JsonProperty("has_draft")
        public final boolean hasDraft;

        /** ReceivedAt is the latest activity timestamp. */
        @JsonProperty("received_at")
        public final String receivedAt;

        /** MatchedEmailID is the matching email in a search result. */
        @JsonInclude(JsonInclude.Include.NON_EMPTY)
        @JsonProperty("matched_email_id")
        public final String matchedEmailId;

        /** Construct InboxThread from its wire fields. */
        @JsonCreator
        public InboxThread(
                @JsonProperty("id") String id,
                @JsonProperty("subject") String subject,
                @JsonProperty("folder") String folder,
                @JsonProperty("read") boolean read,
                @JsonProperty("email_count") long emailCount,
                @JsonProperty("has_attachment") boolean hasAttachment,
                @JsonProperty("has_draft") boolean hasDraft,
                @JsonProperty("received_at") String receivedAt,
                @JsonProperty("matched_email_id") String matchedEmailId) {
            this.id = id == null ? "" : id;
            this.subject = subject == null ? "" : subject;
            this.folder = folder == null ? "" : folder;
            this.read = read;
            this.emailCount = emailCount;
            this.hasAttachment = hasAttachment;
            this.hasDraft = hasDraft;
            this.receivedAt = receivedAt == null ? "" : receivedAt;
            this.matchedEmailId = matchedEmailId == null ? "" : matchedEmailId;
        }
    }

    /** Is one page of thread summaries. */
    public static final class InboxThreadPage {
        /** Data contains thread summaries. */
        @JsonProperty("data")
        public final List<InboxThread> data;

        /** HasMore indicates another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct InboxThreadPage from its wire fields. */
        @JsonCreator
        public InboxThreadPage(
                @JsonProperty("data") List<InboxThread> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Exposes message metadata without body or attachments. */
    public static final class InboxThreadEmail {
        /** ID is the message ID. */
        @JsonProperty("id")
        public final String id;

        /** Direction is inbound or outbound. */
        @JsonProperty("direction")
        public final String direction;

        /** From is the sender. */
        @JsonProperty("from")
        public final String from;

        /** To lists recipients. */
        @JsonProperty("to")
        public final List<String> to;

        /** Subject is the message subject. */
        @JsonProperty("subject")
        public final String subject;

        /** Read reports read state. */
        @JsonProperty("read")
        public final boolean read;

        /** ReceivedAt is the arrival or send timestamp. */
        @JsonProperty("received_at")
        public final String receivedAt;

        /** Construct InboxThreadEmail from its wire fields. */
        @JsonCreator
        public InboxThreadEmail(
                @JsonProperty("id") String id,
                @JsonProperty("direction") String direction,
                @JsonProperty("from") String from,
                @JsonProperty("to") List<String> to,
                @JsonProperty("subject") String subject,
                @JsonProperty("read") boolean read,
                @JsonProperty("received_at") String receivedAt) {
            this.id = id == null ? "" : id;
            this.direction = direction == null ? "" : direction;
            this.from = from == null ? "" : from;
            this.to = to == null ? Collections.emptyList() : to;
            this.subject = subject == null ? "" : subject;
            this.read = read;
            this.receivedAt = receivedAt == null ? "" : receivedAt;
        }
    }

    /** Is one page of email metadata. */
    public static final class InboxThreadEmailPage {
        /** Data contains email metadata. */
        @JsonProperty("data")
        public final List<InboxThreadEmail> data;

        /** HasMore indicates another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct InboxThreadEmailPage from its wire fields. */
        @JsonCreator
        public InboxThreadEmailPage(
                @JsonProperty("data") List<InboxThreadEmail> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Contains metadata without message bodies or attachments. */
    public static final class InboxDraft {
        /** ID is the draft ID. */
        @JsonProperty("id")
        public final String id;

        /** Type is standalone or reply. */
        @JsonProperty("type")
        public final String type;

        /** ThreadID is the reply thread, if any. */
        @JsonProperty("thread_id")
        public final String threadId;

        /** ReplyToEmailID is the replied-to email, if any. */
        @JsonProperty("reply_to_email_id")
        public final String replyToEmailId;

        /** Subject is the message subject. */
        @JsonProperty("subject")
        public final String subject;

        /** To lists recipients. */
        @JsonProperty("to")
        public final List<String> to;

        /** CreatedAt is the creation time. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** UpdatedAt is the latest update time. */
        @JsonProperty("updated_at")
        public final String updatedAt;

        /** Construct InboxDraft from its wire fields. */
        @JsonCreator
        public InboxDraft(
                @JsonProperty("id") String id,
                @JsonProperty("type") String type,
                @JsonProperty("thread_id") String threadId,
                @JsonProperty("reply_to_email_id") String replyToEmailId,
                @JsonProperty("subject") String subject,
                @JsonProperty("to") List<String> to,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("updated_at") String updatedAt) {
            this.id = id == null ? "" : id;
            this.type = type == null ? "" : type;
            this.threadId = threadId == null ? "" : threadId;
            this.replyToEmailId = replyToEmailId == null ? "" : replyToEmailId;
            this.subject = subject == null ? "" : subject;
            this.to = to == null ? Collections.emptyList() : to;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.updatedAt = updatedAt == null ? "" : updatedAt;
        }
    }

    /** Is one page of unsent draft metadata. */
    public static final class InboxDraftPage {
        /** Data contains draft metadata. */
        @JsonProperty("data")
        public final List<InboxDraft> data;

        /** HasMore indicates another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct InboxDraftPage from its wire fields. */
        @JsonCreator
        public InboxDraftPage(
                @JsonProperty("data") List<InboxDraft> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }
}
