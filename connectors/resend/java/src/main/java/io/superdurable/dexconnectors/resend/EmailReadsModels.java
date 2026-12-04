// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Typed inputs and projected results for Resend EmailReads queries. */
public final class EmailReadsModels {
    private EmailReadsModels() {}

    /** Resend fields for GetReceivedEmailInput. */
    public static final class GetReceivedEmailInput {
        /** ID is the received email ID. */
        @JsonProperty("id")
        public final String id;

        /** Construct GetReceivedEmailInput from its wire fields. */
        @JsonCreator
        public GetReceivedEmailInput(@JsonProperty("id") String id) {
            this.id = id == null ? "" : id;
        }
    }

    /** Resend fields for EmailAttachment. */
    public static final class EmailAttachment {
        /** ID is the attachment ID. */
        @JsonProperty("id")
        public final String id;

        /** Filename is the optional original filename. */
        @JsonProperty("filename")
        public final String filename;

        /** ContentType is the MIME content type. */
        @JsonProperty("content_type")
        public final String contentType;

        /** ContentID identifies an inline attachment. */
        @JsonProperty("content_id")
        public final String contentId;

        /** ContentDisposition is inline or attachment. */
        @JsonProperty("content_disposition")
        public final String contentDisposition;

        /** Size is the attachment size in bytes. */
        @JsonProperty("size")
        public final long size;

        /** Construct EmailAttachment from its wire fields. */
        @JsonCreator
        public EmailAttachment(
                @JsonProperty("id") String id,
                @JsonProperty("filename") String filename,
                @JsonProperty("content_type") String contentType,
                @JsonProperty("content_id") String contentId,
                @JsonProperty("content_disposition") String contentDisposition,
                @JsonProperty("size") long size) {
            this.id = id == null ? "" : id;
            this.filename = filename == null ? "" : filename;
            this.contentType = contentType == null ? "" : contentType;
            this.contentId = contentId == null ? "" : contentId;
            this.contentDisposition = contentDisposition == null ? "" : contentDisposition;
            this.size = size;
        }
    }

    /** Resend fields for ReceivedEmail. */
    public static final class ReceivedEmail {
        /** ID is the received email ID. */
        @JsonProperty("id")
        public final String id;

        /** From is the sender address. */
        @JsonProperty("from")
        public final String from;

        /** To contains recipient addresses. */
        @JsonProperty("to")
        public final List<String> to;

        /** Subject is the email subject. */
        @JsonProperty("subject")
        public final String subject;

        /** MessageID is the original email Message-ID header. */
        @JsonProperty("message_id")
        public final String messageId;

        /** CreatedAt is the provider receive timestamp. */
        @JsonProperty("created_at")
        public final String createdAt;

        /** Attachments contains safe attachment metadata. */
        @JsonProperty("attachments")
        public final List<EmailAttachment> attachments;

        /** Construct ReceivedEmail from its wire fields. */
        @JsonCreator
        public ReceivedEmail(
                @JsonProperty("id") String id,
                @JsonProperty("from") String from,
                @JsonProperty("to") List<String> to,
                @JsonProperty("subject") String subject,
                @JsonProperty("message_id") String messageId,
                @JsonProperty("created_at") String createdAt,
                @JsonProperty("attachments") List<EmailAttachment> attachments) {
            this.id = id == null ? "" : id;
            this.from = from == null ? "" : from;
            this.to = to == null ? Collections.emptyList() : to;
            this.subject = subject == null ? "" : subject;
            this.messageId = messageId == null ? "" : messageId;
            this.createdAt = createdAt == null ? "" : createdAt;
            this.attachments = attachments == null ? Collections.emptyList() : attachments;
        }
    }

    /** Resend fields for ListReceivedEmailsInput. */
    public static final class ListReceivedEmailsInput {
        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive received-email ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListReceivedEmailsInput from its wire fields. */
        @JsonCreator
        public ListReceivedEmailsInput(
                @JsonProperty("limit") long limit, @JsonProperty("after") String after) {
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for ReceivedEmailPage. */
    public static final class ReceivedEmailPage {
        /** Data contains received-email metadata. */
        @JsonProperty("data")
        public final List<ReceivedEmail> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct ReceivedEmailPage from its wire fields. */
        @JsonCreator
        public ReceivedEmailPage(
                @JsonProperty("data") List<ReceivedEmail> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetEmailAttachmentInput. */
    public static final class GetEmailAttachmentInput {
        /** EmailID is the sent email ID. */
        @JsonProperty("emailId")
        public final String emailId;

        /** AttachmentID is the attachment ID. */
        @JsonProperty("attachmentId")
        public final String attachmentId;

        /** Construct GetEmailAttachmentInput from its wire fields. */
        @JsonCreator
        public GetEmailAttachmentInput(
                @JsonProperty("emailId") String emailId,
                @JsonProperty("attachmentId") String attachmentId) {
            this.emailId = emailId == null ? "" : emailId;
            this.attachmentId = attachmentId == null ? "" : attachmentId;
        }
    }

    /** Resend fields for ListEmailAttachmentsInput. */
    public static final class ListEmailAttachmentsInput {
        /** EmailID is the sent email ID. */
        @JsonProperty("emailId")
        public final String emailId;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive attachment ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListEmailAttachmentsInput from its wire fields. */
        @JsonCreator
        public ListEmailAttachmentsInput(
                @JsonProperty("emailId") String emailId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.emailId = emailId == null ? "" : emailId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }

    /** Resend fields for EmailAttachmentPage. */
    public static final class EmailAttachmentPage {
        /** Data contains attachment metadata without signed download URLs. */
        @JsonProperty("data")
        public final List<EmailAttachment> data;

        /** HasMore reports whether another page exists. */
        @JsonProperty("has_more")
        public final boolean hasMore;

        /** Construct EmailAttachmentPage from its wire fields. */
        @JsonCreator
        public EmailAttachmentPage(
                @JsonProperty("data") List<EmailAttachment> data,
                @JsonProperty("has_more") boolean hasMore) {
            this.data = data == null ? Collections.emptyList() : data;
            this.hasMore = hasMore;
        }
    }

    /** Resend fields for GetReceivedEmailAttachmentInput. */
    public static final class GetReceivedEmailAttachmentInput {
        /** EmailID is the received email ID. */
        @JsonProperty("emailId")
        public final String emailId;

        /** AttachmentID is the attachment ID. */
        @JsonProperty("attachmentId")
        public final String attachmentId;

        /** Construct GetReceivedEmailAttachmentInput from its wire fields. */
        @JsonCreator
        public GetReceivedEmailAttachmentInput(
                @JsonProperty("emailId") String emailId,
                @JsonProperty("attachmentId") String attachmentId) {
            this.emailId = emailId == null ? "" : emailId;
            this.attachmentId = attachmentId == null ? "" : attachmentId;
        }
    }

    /** Resend fields for ListReceivedEmailAttachmentsInput. */
    public static final class ListReceivedEmailAttachmentsInput {
        /** EmailID is the received email ID. */
        @JsonProperty("emailId")
        public final String emailId;

        /** Limit is the page size, from 1 through 100; zero uses Resend's default. */
        @JsonProperty("limit")
        public final long limit;

        /** After is the exclusive attachment ID cursor. */
        @JsonProperty("after")
        public final String after;

        /** Construct ListReceivedEmailAttachmentsInput from its wire fields. */
        @JsonCreator
        public ListReceivedEmailAttachmentsInput(
                @JsonProperty("emailId") String emailId,
                @JsonProperty("limit") long limit,
                @JsonProperty("after") String after) {
            this.emailId = emailId == null ? "" : emailId;
            this.limit = limit;
            this.after = after == null ? "" : after;
        }
    }
}
