// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** A message's header fields and current mailbox state. */
public class MessageSummary {
    /** Immutable Microsoft Graph message ID. */
    public final String id;
    /** Identifier shared by the messages in a thread. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String conversationId;
    /** Message-ID header exactly as returned by Graph. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String internetMessageId;
    /** Parent mail folder ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String folderId;
    /** Subject truncated to 255 Unicode code points. */
    public final String subject;
    /** Author shown to recipients. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final EmailAddress from;
    /** Mailbox that actually sent the message. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final EmailAddress sender;
    /** Up to 50 Reply-To addresses. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<EmailAddress> replyTo;
    /** Up to 50 primary recipients. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<EmailAddress> to;
    /** Up to 50 copied recipients. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<EmailAddress> cc;
    /** UTC RFC 3339 receipt time. */
    public final String receivedAt;
    /** UTC RFC 3339 send time, omitted for drafts. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String sentAt;
    /** Whether the message is marked read. */
    public final boolean isRead;
    /** Whether the message is an unsent draft. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isDraft;
    /** Provider follow-up status. Missing flags become notFlagged. */
    public final String flagStatus;
    /** Up to 25 message categories. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> categories;
    /** Provider importance, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String importance;
    /** Whether Graph reports attachments other than inline images. */
    public final boolean hasAttachments;
    /** Body preview truncated to 255 Unicode code points. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String preview;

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
     */
    @JsonCreator
    public MessageSummary(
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
            @JsonProperty("preview") String preview) {
        this.id = id;
        this.conversationId = conversationId;
        this.internetMessageId = internetMessageId;
        this.folderId = folderId;
        this.subject = subject;
        this.from = from;
        this.sender = sender;
        this.replyTo = MessageResults.immutableList(replyTo);
        this.to = MessageResults.immutableList(to);
        this.cc = MessageResults.immutableList(cc);
        this.receivedAt = receivedAt;
        this.sentAt = sentAt;
        this.isRead = isRead;
        this.isDraft = isDraft;
        this.flagStatus = flagStatus;
        this.categories = MessageResults.immutableList(categories);
        this.importance = importance;
        this.hasAttachments = hasAttachments;
        this.preview = preview;
    }
}
