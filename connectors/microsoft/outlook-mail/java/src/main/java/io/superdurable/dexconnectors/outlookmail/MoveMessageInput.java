// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Move a message to an existing folder of the same mailbox. */
public final class MoveMessageInput {
    /** Immutable Microsoft Graph message ID. */
    public final String messageId;
    /** Destination folder ID or a well-known name such as archive. */
    public final String destinationFolder;

    /**
     * Construct the message operation value.
     *
     * @param messageId Immutable Microsoft Graph message ID.
     * @param destinationFolder Destination folder ID or a well-known name such as archive.
     */
    @JsonCreator
    public MoveMessageInput(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("destinationFolder") String destinationFolder) {
        this.messageId = messageId == null ? "" : messageId;
        this.destinationFolder = destinationFolder == null ? "" : destinationFolder;
    }
}
