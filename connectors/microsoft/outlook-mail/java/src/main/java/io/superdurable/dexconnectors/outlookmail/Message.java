// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** A message with bounded body text and attachment metadata. */
public final class Message extends MessageSummary {
    /** Up to 50 blind-copied recipients when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<EmailAddress> bcc;
    /** Plain text, bounded to 64 KiB of UTF-8. */
    public final String text;
    /** Whether the text exceeded the byte limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isTextTruncated;
    /** text for provider plain text or html for extracted text. */
    public final String textSource;
    /** Outlook link supplied by Microsoft Graph. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String webLink;
    /** Up to 50 attachments without their content. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<Attachment> attachments;
    /** Whether additional attachments were present. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isAttachmentListTruncated;

    /**
     * Construct the response value.
     *
     * @param id Immutable Microsoft Graph message ID.
     * @param conversationId Identifier shared by the messages in a thread.
     * @param internetMessageId Message-ID header exactly as returned by Graph.
     * @param folderId Parent mail folder ID.
     * @param subject Subject truncated to 255 Unicode code points.
     * @param from Author shown to recipients.
     * @param sender Mailbox that actually sent the message.
     * @param replyTo Up to 50 Reply-To addresses.
     * @param to Up to 50 primary recipients.
     * @param cc Up to 50 copied recipients.
     * @param receivedAt UTC RFC 3339 receipt time.
     * @param sentAt UTC RFC 3339 send time, omitted for drafts.
     * @param isRead Whether the message is marked read.
     * @param isDraft Whether the message is an unsent draft.
     * @param flagStatus Provider follow-up status. Missing flags become notFlagged.
     * @param categories Up to 25 message categories.
     * @param importance Provider importance, when available.
     * @param hasAttachments Whether Graph reports attachments other than inline images.
     * @param preview Body preview truncated to 255 Unicode code points.
     * @param bcc Up to 50 blind-copied recipients when available.
     * @param text Plain text, bounded to 64 KiB of UTF-8.
     * @param isTextTruncated Whether the text exceeded the byte limit.
     * @param textSource text for provider plain text or html for extracted text.
     * @param webLink Outlook link supplied by Microsoft Graph.
     * @param attachments Up to 50 attachments without their content.
     * @param isAttachmentListTruncated Whether additional attachments were present.
     */
    @JsonCreator
    public Message(
            @JsonProperty("id") String id,
            @JsonProperty("conversationId") String conversationId,
            @JsonProperty("internetMessageId") String internetMessageId,
            @JsonProperty("folderId") String folderId,
            @JsonProperty("subject") String subject,
            @JsonProperty("from") EmailAddress from,
            @JsonProperty("sender") EmailAddress sender,
            @JsonProperty("replyTo") List<EmailAddress> replyTo,
            @JsonProperty("to") List<EmailAddress> to,
            @JsonProperty("cc") List<EmailAddress> cc,
            @JsonProperty("receivedAt") String receivedAt,
            @JsonProperty("sentAt") String sentAt,
            @JsonProperty("isRead") boolean isRead,
            @JsonProperty("isDraft") boolean isDraft,
            @JsonProperty("flagStatus") String flagStatus,
            @JsonProperty("categories") List<String> categories,
            @JsonProperty("importance") String importance,
            @JsonProperty("hasAttachments") boolean hasAttachments,
            @JsonProperty("preview") String preview,
            @JsonProperty("bcc") List<EmailAddress> bcc,
            @JsonProperty("text") String text,
            @JsonProperty("isTextTruncated") boolean isTextTruncated,
            @JsonProperty("textSource") String textSource,
            @JsonProperty("webLink") String webLink,
            @JsonProperty("attachments") List<Attachment> attachments,
            @JsonProperty("isAttachmentListTruncated") boolean isAttachmentListTruncated) {
        super(id, conversationId, internetMessageId, folderId, subject, from, sender, replyTo, to, cc,
                receivedAt, sentAt, isRead, isDraft, flagStatus, categories, importance, hasAttachments, preview);
        this.bcc = MessageResults.immutableList(bcc);
        this.text = text;
        this.isTextTruncated = isTextTruncated;
        this.textSource = textSource;
        this.webLink = webLink;
        this.attachments = MessageResults.immutableList(attachments);
        this.isAttachmentListTruncated = isAttachmentListTruncated;
    }
}
