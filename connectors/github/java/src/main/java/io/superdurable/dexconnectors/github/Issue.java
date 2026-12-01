// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Issue is one repository issue with a bounded body. */
public final class Issue {
    /** Number is the issue number within its repository. */
    public final long number;
    /** NodeID is GitHub's global node ID for the issue, such as I_kwDOAbCdEs4AAAAM. */
    public final String nodeId;
    /** Title is the trimmed issue title, bounded to 1024 bytes. */
    public final String title;
    /** Body is the beginning of the Markdown body, bounded by ListIssuesInput.MaxBodyCharacters. It keeps the hidden marker comment of an issue that createIssue wrote. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String body;
    /** BodyTruncated reports that Body omits the end of the issue body. */
    public final boolean bodyTruncated;
    /** State is open or closed. */
    public final String state;
    /** StateReason is GitHub's reason for the state, such as completed, not_planned, or reopened, when set. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String stateReason;
    /** URL is the issue's GitHub web URL, or empty when GitHub returns an unsafe URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** AuthorLogin is the login of the account that opened the issue, or empty when GitHub omits it. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorLogin;
    /** Labels holds up to 100 label names, each bounded to 256 bytes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Assignees holds up to 100 assignee logins. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> assignees;
    /** Comments is the number of comments on the issue. */
    public final long comments;
    /** CreatedAt is the creation time in UTC. */
    public final Rfc3339NanoTimestamp createdAt;
    /** UpdatedAt is the last update time in UTC. */
    public final Rfc3339NanoTimestamp updatedAt;
    /** ClosedAt is the close time in UTC, absent for an open issue. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp closedAt;

    /** Construct the typed value. */
    @JsonCreator
    public Issue(
            @JsonProperty("number") long number,
            @JsonProperty("nodeId") String nodeId,
            @JsonProperty("title") String title,
            @JsonProperty("body") String body,
            @JsonProperty("bodyTruncated") boolean bodyTruncated,
            @JsonProperty("state") String state,
            @JsonProperty("stateReason") String stateReason,
            @JsonProperty("url") String url,
            @JsonProperty("authorLogin") String authorLogin,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("assignees") List<String> assignees,
            @JsonProperty("comments") long comments,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("updatedAt") Rfc3339NanoTimestamp updatedAt,
            @JsonProperty("closedAt") Rfc3339NanoTimestamp closedAt) {
        this.number = number;
        this.nodeId = nodeId == null ? "" : nodeId;
        this.title = title == null ? "" : title;
        this.body = body == null ? "" : body;
        this.bodyTruncated = bodyTruncated;
        this.state = state == null ? "" : state;
        this.stateReason = stateReason == null ? "" : stateReason;
        this.url = url == null ? "" : url;
        this.authorLogin = authorLogin == null ? "" : authorLogin;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
        this.assignees = assignees == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(assignees));
        this.comments = comments;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
        this.closedAt = closedAt;
    }
}
