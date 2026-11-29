// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.Collections;
import java.util.List;

/** Inputs and delivery acknowledgements for Resend inbox message writes. */
public final class InboxMessageWriteModels {
    private InboxMessageWriteModels() {}

    /** Input for replyInboxThreadEmail. */
    public static final class ReplyInboxThreadEmailInput {
        /** InboxID is the inbox ID or address. */
        public final String inboxId;

        /** ThreadID is the thread ID. */
        public final String threadId;

        /** EmailID is the email ID. */
        public final String emailId;

        /** Html is the HTML body; supply Html or Text. */
        public final String html;

        /** Text is the plain-text body; supply Html or Text. */
        public final String text;

        /** Subject overrides the default reply subject. */
        public final String subject;

        /** ReplyAll copies all eligible original recipients. */
        public final boolean replyAll;

        /** Cc adds CC recipients. */
        public final List<String> cc;

        /** Bcc adds BCC recipients. */
        public final List<String> bcc;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public ReplyInboxThreadEmailInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("emailId") String emailId,
                @JsonProperty("html") String html,
                @JsonProperty("text") String text,
                @JsonProperty("subject") String subject,
                @JsonProperty("replyAll") boolean replyAll,
                @JsonProperty("cc") List<String> cc,
                @JsonProperty("bcc") List<String> bcc) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.emailId = emailId == null ? "" : emailId;
            this.html = html == null ? "" : html;
            this.text = text == null ? "" : text;
            this.subject = subject == null ? "" : subject;
            this.replyAll = replyAll;
            this.cc = cc == null ? Collections.emptyList() : cc;
            this.bcc = bcc == null ? Collections.emptyList() : bcc;
        }
    }

    /** Input for forwardInboxThreadEmail. */
    public static final class ForwardInboxThreadEmailInput {
        /** InboxID is the inbox ID or address. */
        public final String inboxId;

        /** ThreadID is the thread ID. */
        public final String threadId;

        /** EmailID is the email ID. */
        public final String emailId;

        /** To contains at least one recipient address. */
        public final List<String> to;

        /** Cc adds CC recipients. */
        public final List<String> cc;

        /** Bcc adds BCC recipients. */
        public final List<String> bcc;

        /** Html is an optional HTML note above the forwarded message. */
        public final String html;

        /** Text is an optional plain-text note above the forwarded message. */
        public final String text;

        /** Subject overrides the default forward subject. */
        public final String subject;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public ForwardInboxThreadEmailInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("emailId") String emailId,
                @JsonProperty("to") List<String> to,
                @JsonProperty("cc") List<String> cc,
                @JsonProperty("bcc") List<String> bcc,
                @JsonProperty("html") String html,
                @JsonProperty("text") String text,
                @JsonProperty("subject") String subject) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.threadId = threadId == null ? "" : threadId;
            this.emailId = emailId == null ? "" : emailId;
            this.to = to == null ? Collections.emptyList() : to;
            this.cc = cc == null ? Collections.emptyList() : cc;
            this.bcc = bcc == null ? Collections.emptyList() : bcc;
            this.html = html == null ? "" : html;
            this.text = text == null ? "" : text;
            this.subject = subject == null ? "" : subject;
        }
    }

    /** Input for createInboxDraft. */
    public static final class CreateInboxDraftInput {
        /** InboxID is the inbox ID or address. */
        public final String inboxId;

        /** To lists recipients. */
        public final List<String> to;

        /** Cc lists CC recipients. */
        public final List<String> cc;

        /** Bcc lists BCC recipients. */
        public final List<String> bcc;

        /** Subject is the optional draft subject. */
        public final String subject;

        /** Text is the optional plain-text body. */
        public final String text;

        /** Html is the optional HTML body. */
        public final String html;

        /** ThreadID identifies the reply thread when paired with ReplyToEmailID. */
        public final String threadId;

        /** ReplyToEmailID identifies the replied-to email when paired with ThreadID. */
        public final String replyToEmailId;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public CreateInboxDraftInput(
                @JsonProperty("inboxId") String inboxId,
                @JsonProperty("to") List<String> to,
                @JsonProperty("cc") List<String> cc,
                @JsonProperty("bcc") List<String> bcc,
                @JsonProperty("subject") String subject,
                @JsonProperty("text") String text,
                @JsonProperty("html") String html,
                @JsonProperty("threadId") String threadId,
                @JsonProperty("replyToEmailId") String replyToEmailId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.to = to == null ? Collections.emptyList() : to;
            this.cc = cc == null ? Collections.emptyList() : cc;
            this.bcc = bcc == null ? Collections.emptyList() : bcc;
            this.subject = subject == null ? "" : subject;
            this.text = text == null ? "" : text;
            this.html = html == null ? "" : html;
            this.threadId = threadId == null ? "" : threadId;
            this.replyToEmailId = replyToEmailId == null ? "" : replyToEmailId;
        }
    }

    /** Input for sendInboxDraft. */
    public static final class SendInboxDraftInput {
        /** InboxID is the inbox ID or address. */
        public final String inboxId;

        /** DraftID is the draft ID. */
        public final String draftId;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SendInboxDraftInput(
                @JsonProperty("inboxId") String inboxId, @JsonProperty("draftId") String draftId) {
            this.inboxId = inboxId == null ? "" : inboxId;
            this.draftId = draftId == null ? "" : draftId;
        }
    }

    /** Provider acknowledgement containing the sent message ID. */
    public static final class SentInboxDraft {
        /** Provider identifier of the sent message. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SentInboxDraft(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Provider acknowledgement containing the sent message ID. */
    public static final class SentInboxThreadEmail {
        /** Provider identifier of the sent message. */
        public final String id;

        /** Restore the declared fields from Dex. */
        @JsonCreator
        public SentInboxThreadEmail(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }
}
