// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** The sent message, or the draft to inspect after an uncertain result. */
public final class SentMessage {
    /** Immutable Graph message ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String messageId;
    /** Message-ID header when Graph supplied one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String internetMessageId;
    /** Graph conversation ID. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String conversationId;
    /** Subject stored by Exchange. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String subject;
    /** To, Cc, and Bcc addresses in that order. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> recipients;
    /** Draft marker derived from the stable Dex Call ID. */
    public final String idempotencyMarker;
    /** Whether an earlier send was confirmed on read-back. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean wasAlreadySent;

    /**
     * Construct the operation value.
     *
     * @param messageId Immutable Graph message ID.
     * @param internetMessageId Message-ID header when Graph supplied one.
     * @param conversationId Graph conversation ID.
     * @param subject Subject stored by Exchange.
     * @param recipients To, Cc, and Bcc addresses in that order.
     * @param idempotencyMarker Draft marker derived from the stable Dex Call ID.
     * @param wasAlreadySent Whether an earlier send was confirmed on read-back.
     */
    @JsonCreator
    public SentMessage(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("internetMessageId") String internetMessageId,
            @JsonProperty("conversationId") String conversationId,
            @JsonProperty("subject") String subject,
            @JsonProperty("recipients") List<String> recipients,
            @JsonProperty("idempotencyMarker") String idempotencyMarker,
            @JsonProperty("wasAlreadySent") boolean wasAlreadySent) {
        this.messageId = messageId;
        this.internetMessageId = internetMessageId;
        this.conversationId = conversationId;
        this.subject = subject;
        this.recipients = MessageResults.immutableList(recipients);
        this.idempotencyMarker = idempotencyMarker;
        this.wasAlreadySent = wasAlreadySent;
    }
}
