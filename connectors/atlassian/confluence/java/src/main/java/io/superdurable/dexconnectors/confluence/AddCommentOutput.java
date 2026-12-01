// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** Reference for an added footer comment. Other branches echo the requested page ID. */
public final class AddCommentOutput {
    /** Requested numeric page ID. */
    public final String pageId;
    /** Numeric comment ID, when an added comment is confirmed. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String commentId;
    /** Creation time, or zero when not available. */
    public final Rfc3339NanoTimestamp createdAt;
    /** Whether reading the page’s comments confirmed the write. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isConfirmedByReadBack;

    /** Construct the result from its wire fields. */
    @JsonCreator public AddCommentOutput(@JsonProperty("pageId") String pageId,
            @JsonProperty("commentId") String commentId, @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("isConfirmedByReadBack") boolean isConfirmedByReadBack) {
        this.pageId = pageId == null ? "" : pageId;
        this.commentId = commentId == null ? "" : commentId;
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.isConfirmedByReadBack = isConfirmedByReadBack;
    }
}
