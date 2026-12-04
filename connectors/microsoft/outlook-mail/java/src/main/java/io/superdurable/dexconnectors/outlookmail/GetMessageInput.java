// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Identifies the message to read without changing its read state. */
public final class GetMessageInput {
    /** Immutable Microsoft Graph message ID from a previous search or read. */
    public final String messageId;

    /**
     * Select a message returned by an earlier search or read.
     *
     * @param messageId Immutable Microsoft Graph message ID.
     */
    @JsonCreator
    public GetMessageInput(@JsonProperty("messageId") String messageId) {
        this.messageId = messageId == null ? "" : messageId;
    }
}
