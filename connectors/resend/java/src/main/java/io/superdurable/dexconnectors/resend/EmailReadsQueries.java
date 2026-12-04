// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.resend;

import static io.superdurable.dexconnectors.resend.ResendClient.*;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.resend.EmailReadsModels.*;
import io.superdurable.dexconnectors.sdk.Query;

import java.util.*;

final class EmailReadsQueries {
    private EmailReadsQueries() {}

    private static EmailAttachment decodeEmailAttachment(JsonNode fields) {
        return new EmailAttachment(
                text(field(fields, "id")),
                text(field(fields, "filename")),
                text(field(fields, "content_type")),
                text(field(fields, "content_id")),
                text(field(fields, "content_disposition")),
                integer(field(fields, "size")));
    }

    private static ReceivedEmail decodeReceivedEmail(JsonNode fields) {
        return new ReceivedEmail(
                text(field(fields, "id")),
                text(field(fields, "from")),
                records(field(fields, "to"), false, ResendClient::text),
                text(field(fields, "subject")),
                text(field(fields, "message_id")),
                text(field(fields, "created_at")),
                records(
                        field(fields, "attachments"),
                        false,
                        row -> decodeEmailAttachment(object(row))));
    }

    private static ReceivedEmailPage decodeReceivedEmailPage(JsonNode fields) {
        return new ReceivedEmailPage(
                records(field(fields, "data"), true, row -> decodeReceivedEmail(object(row))),
                flag(fields, "has_more"));
    }

    private static EmailAttachmentPage decodeEmailAttachmentPage(JsonNode fields) {
        return new EmailAttachmentPage(
                records(field(fields, "data"), true, row -> decodeEmailAttachment(object(row))),
                flag(fields, "has_more"));
    }

    static Query<GetReceivedEmailInput, ReceivedEmail> getReceivedEmail(ResendClient client) {
        return client.resourceQuery(
                "getReceivedEmail",
                "found",
                new ReceivedEmail(
                        "", "", Collections.emptyList(), "", "", "", Collections.emptyList()),
                input -> {
                    if (input == null || isBlank(input.id)) return null;
                    return "/emails/receiving/" + encodedSegment(input.id);
                },
                fields -> {
                    ReceivedEmail value = decodeReceivedEmail(fields);
                    if (value.id.isEmpty() || value.from.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListReceivedEmailsInput, ReceivedEmailPage> listReceivedEmails(
            ResendClient client) {
        return client.resourceQuery(
                "listReceivedEmails",
                "listed",
                new ReceivedEmailPage(Collections.emptyList(), false),
                input -> {
                    if (input == null) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/emails/receiving" + query;
                },
                EmailReadsQueries::decodeReceivedEmailPage);
    }

    static Query<GetEmailAttachmentInput, EmailAttachment> getEmailAttachment(ResendClient client) {
        return client.resourceQuery(
                "getEmailAttachment",
                "found",
                new EmailAttachment("", "", "", "", "", 0),
                input -> {
                    if (input == null || isBlank(input.emailId) || isBlank(input.attachmentId))
                        return null;
                    return "/emails/"
                            + encodedSegment(input.emailId)
                            + "/attachments/"
                            + encodedSegment(input.attachmentId);
                },
                fields -> {
                    EmailAttachment value = decodeEmailAttachment(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListEmailAttachmentsInput, EmailAttachmentPage> listEmailAttachments(
            ResendClient client) {
        return client.resourceQuery(
                "listEmailAttachments",
                "listed",
                new EmailAttachmentPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.emailId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/emails/" + encodedSegment(input.emailId) + "/attachments" + query;
                },
                EmailReadsQueries::decodeEmailAttachmentPage);
    }

    static Query<GetReceivedEmailAttachmentInput, EmailAttachment> getReceivedEmailAttachment(
            ResendClient client) {
        return client.resourceQuery(
                "getReceivedEmailAttachment",
                "found",
                new EmailAttachment("", "", "", "", "", 0),
                input -> {
                    if (input == null || isBlank(input.emailId) || isBlank(input.attachmentId))
                        return null;
                    return "/emails/receiving/"
                            + encodedSegment(input.emailId)
                            + "/attachments/"
                            + encodedSegment(input.attachmentId);
                },
                fields -> {
                    EmailAttachment value = decodeEmailAttachment(fields);
                    if (value.id.isEmpty())
                        throw new IllegalArgumentException("incomplete Resend resource");
                    return value;
                });
    }

    static Query<ListReceivedEmailAttachmentsInput, EmailAttachmentPage>
            listReceivedEmailAttachments(ResendClient client) {
        return client.resourceQuery(
                "listReceivedEmailAttachments",
                "listed",
                new EmailAttachmentPage(Collections.emptyList(), false),
                input -> {
                    if (input == null || isBlank(input.emailId)) return null;
                    String query = pageQuery(input.limit, input.after, false);
                    if (query == null) return null;
                    return "/emails/receiving/"
                            + encodedSegment(input.emailId)
                            + "/attachments"
                            + query;
                },
                EmailReadsQueries::decodeEmailAttachmentPage);
    }
}
