// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.asana;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/**
 * AddCommentOutput identifies the added comment. On notFound, providerRejected, and uncertain,
 * CommentID is empty and TaskID echoes the request.
 */
public final class AddCommentOutput {
    /** TaskID echoes the requested task. */
    @JsonProperty("taskId")
    public final String taskId;

    /** CommentID is the new comment story's gid. */
    @JsonProperty("commentId")
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String commentId;

    /** Author is the user that wrote the comment, the connection's user. */
    @JsonProperty("author")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final UserReference author;

    /** CreatedAt is when Asana stored the comment. */
    @JsonProperty("createdAt")
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;

    /** Construct AddCommentOutput from its wire fields. */
    @JsonCreator
    public AddCommentOutput(
            @JsonProperty("taskId") String taskId,
            @JsonProperty("commentId") String commentId,
            @JsonProperty("author") UserReference author,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt) {
        this.taskId = taskId == null ? "" : taskId;
        this.commentId = commentId == null ? "" : commentId;
        this.author = author;
        this.createdAt = createdAt;
    }
}
