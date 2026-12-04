// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** The Outlook Mail message's resulting read state, follow-up flag, and categories. */
public final class MessageFlags {
    /** Immutable message ID. */
    public final String messageId;
    /** Whether the message is marked read. */
    public final boolean isRead;
    /** The provider follow-up flag status. */
    public final String flagStatus;
    /** The resulting message categories. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> categories;
    /** Whether every requested value was present before the attempt. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean wasAlreadyApplied;

    /**
     * Construct the message operation value.
     *
     * @param messageId Immutable message ID.
     * @param isRead Whether the message is marked read.
     * @param flagStatus The provider follow-up flag status.
     * @param categories The resulting message categories.
     * @param wasAlreadyApplied Whether every requested value was present before the attempt.
     */
    @JsonCreator
    public MessageFlags(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("isRead") boolean isRead,
            @JsonProperty("flagStatus") String flagStatus,
            @JsonProperty("categories") List<String> categories,
            @JsonProperty("wasAlreadyApplied") boolean wasAlreadyApplied) {
        this.messageId = messageId;
        this.isRead = isRead;
        this.flagStatus = flagStatus;
        this.categories = MessageResults.immutableList(categories);
        this.wasAlreadyApplied = wasAlreadyApplied;
    }
}
