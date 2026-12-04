// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** The resulting location of an Outlook Mail message. */
public final class MovedMessage {
    /** Immutable message ID. */
    public final String messageId;
    /** Resolved destination folder ID. */
    public final String destinationFolderId;
    /** Display name of the destination when supplied by Graph. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String destinationFolderName;
    /** Whether the message was already in the destination. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean wasAlreadyMoved;

    /**
     * Construct the message operation value.
     *
     * @param messageId Immutable message ID.
     * @param destinationFolderId Resolved destination folder ID.
     * @param destinationFolderName Display name of the destination when supplied by Graph.
     * @param wasAlreadyMoved Whether the message was already in the destination.
     */
    @JsonCreator
    public MovedMessage(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("destinationFolderId") String destinationFolderId,
            @JsonProperty("destinationFolderName") String destinationFolderName,
            @JsonProperty("wasAlreadyMoved") boolean wasAlreadyMoved) {
        this.messageId = messageId;
        this.destinationFolderId = destinationFolderId;
        this.destinationFolderName = destinationFolderName;
        this.wasAlreadyMoved = wasAlreadyMoved;
    }
}
