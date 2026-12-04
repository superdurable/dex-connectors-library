// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.trello;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** An added comment reference and the requested card ID. */
public final class AddCommentOutput {
    /** Requested card ID. */
    public final String cardId;

    /** Created comment action ID when confirmed. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String commentId;

    /** Member who added the comment when returned. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorMemberId;

    /** UTC creation time when returned. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;

    /** Construct a AddCommentOutput from its wire fields. */
    @JsonCreator
    public AddCommentOutput(
            @JsonProperty("cardId") String cardId,
            @JsonProperty("commentId") String commentId,
            @JsonProperty("authorMemberId") String authorMemberId,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt) {
        this.cardId = cardId == null ? "" : cardId;
        this.commentId = commentId == null ? "" : commentId;
        this.authorMemberId = authorMemberId == null ? "" : authorMemberId;
        this.createdAt = createdAt;
    }
}
