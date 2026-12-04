// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** One plain-text reply to an existing message. */
public final class ReplyToMessageInput {
    /** Immutable Microsoft Graph ID of the original message. */
    public final String messageId;
    /** Plain-text reply of at most 512 KiB, placed above the quoted original. */
    public final String text;
    /** Whether to include the original To and Cc recipients. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isReplyAll;

    /**
     * Construct the operation value.
     *
     * @param messageId Immutable Microsoft Graph ID of the original message.
     * @param text Plain-text reply of at most 512 KiB, placed above the quoted original.
     * @param isReplyAll Whether to include the original To and Cc recipients.
     */
    @JsonCreator
    public ReplyToMessageInput(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("text") String text,
            @JsonProperty("isReplyAll") boolean isReplyAll) {
        this.messageId = messageId == null ? "" : messageId;
        this.text = text == null ? "" : text;
        this.isReplyAll = isReplyAll;
    }
}
