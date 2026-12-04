// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jira;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** The stored comment and its author, or the requested issue when the write is unconfirmed. */
public final class AddCommentOutput {
    /** Requested Jira issue key or numeric ID. */
    public final String issueIdOrKey;
    /** Numeric comment ID, empty if unconfirmed. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String commentId;
    /** Atlassian account ID returned by Jira, if available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorAccountId;
    /** Creation time in UTC or the zero timestamp if Jira supplied no usable time. */
    public final Rfc3339NanoTimestamp createdAt;
    /** Sorted field IDs Jira identified when refusing the request. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> rejectedFieldIds;

    /**
     * Create the wire-compatible AddCommentOutput value.
     *
     * @param issueIdOrKey Requested Jira issue key or numeric ID.
     * @param commentId Numeric comment ID, empty if unconfirmed.
     * @param authorAccountId Atlassian account ID returned by Jira, if available.
     * @param createdAt Creation time in UTC or the zero timestamp if Jira supplied no usable time.
     * @param rejectedFieldIds Sorted field IDs Jira identified when refusing the request.
     */
    @JsonCreator
    public AddCommentOutput(
            @JsonProperty("issueIdOrKey") String issueIdOrKey,
            @JsonProperty("commentId") String commentId,
            @JsonProperty("authorAccountId") String authorAccountId,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("rejectedFieldIds") List<String> rejectedFieldIds) {
        this.issueIdOrKey = JiraIssueWire.optionalText(issueIdOrKey);
        this.commentId = JiraIssueWire.optionalText(commentId);
        this.authorAccountId = JiraIssueWire.optionalText(authorAccountId);
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.rejectedFieldIds = JiraIssueWire.immutableList(rejectedFieldIds);
    }
}
