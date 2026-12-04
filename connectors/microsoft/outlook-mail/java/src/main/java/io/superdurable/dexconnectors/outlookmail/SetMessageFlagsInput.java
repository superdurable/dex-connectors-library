// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Replace selected Outlook Mail message properties with absolute values. */
public final class SetMessageFlagsInput {
    /** Immutable Microsoft Graph message ID. */
    public final String messageId;
    /** True marks read, false marks unread, and null preserves the current value. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isRead;
    /** One of notFlagged, flagged, or complete. Null preserves the current flag. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String flagStatus;
    /** Replacement category names. Empty clears every category and null preserves them. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final List<String> categories;

    /**
     * Construct the message operation value.
     *
     * @param messageId Immutable Microsoft Graph message ID.
     * @param isRead True marks read, false marks unread, and null preserves the current value.
     * @param flagStatus One of notFlagged, flagged, or complete. Null preserves the current flag.
     * @param categories Replacement category names. Empty clears every category and null preserves them.
     */
    @JsonCreator
    public SetMessageFlagsInput(
            @JsonProperty("messageId") String messageId,
            @JsonProperty("isRead") Boolean isRead,
            @JsonProperty("flagStatus") String flagStatus,
            @JsonProperty("categories") List<String> categories) {
        this.messageId = messageId == null ? "" : messageId;
        this.isRead = isRead;
        this.flagStatus = flagStatus;
        this.categories = MessageResults.immutableList(categories);
    }
}
