// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** Created comment metadata. Other branches echo the requested issue number. */
public final class CreatedIssueComment {
    /** Requested issue number within the repository. */
    public final long issueNumber;
    /** Numeric GitHub REST comment ID. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long commentId;
    /** GitHub web URL when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** UTC creation time. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;

    /** Construct the typed value. */
    @JsonCreator
    public CreatedIssueComment(
            @JsonProperty("issueNumber") long issueNumber,
            @JsonProperty("commentId") long commentId,
            @JsonProperty("url") String url,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt) {
        this.issueNumber = issueNumber;
        this.commentId = commentId;
        this.url = url == null ? "" : url;
        this.createdAt = createdAt;
    }
}
