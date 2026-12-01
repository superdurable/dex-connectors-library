// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** CommitSummary is one commit with a bounded message. It never contains commit email addresses. */
public final class CommitSummary {
    /** SHA is the commit's lowercase hexadecimal SHA-1 or SHA-256 object name. */
    public final String sha;
    /** Message is the beginning of the commit message, bounded by the maxCommitMessageCharacters configuration field. */
    public final String message;
    /** MessageTruncated reports that Message omits the end of the commit message. */
    public final boolean messageTruncated;
    /** AuthorLogin is the GitHub login linked to the commit author, or empty when GitHub links none. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorLogin;
    /** AuthorName is the trimmed Git author name, bounded to 256 bytes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorName;
    /** AuthoredAt is the Git author time in UTC. */
    public final Rfc3339NanoTimestamp authoredAt;
    /** CommittedAt is the Git committer time in UTC. */
    public final Rfc3339NanoTimestamp committedAt;
    /** URL is the commit's GitHub web URL, or empty when GitHub returns an unsafe URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;

    /** Construct the typed value. */
    @JsonCreator
    public CommitSummary(
            @JsonProperty("sha") String sha,
            @JsonProperty("message") String message,
            @JsonProperty("messageTruncated") boolean messageTruncated,
            @JsonProperty("authorLogin") String authorLogin,
            @JsonProperty("authorName") String authorName,
            @JsonProperty("authoredAt") Rfc3339NanoTimestamp authoredAt,
            @JsonProperty("committedAt") Rfc3339NanoTimestamp committedAt,
            @JsonProperty("url") String url) {
        this.sha = sha == null ? "" : sha;
        this.message = message == null ? "" : message;
        this.messageTruncated = messageTruncated;
        this.authorLogin = authorLogin == null ? "" : authorLogin;
        this.authorName = authorName == null ? "" : authorName;
        this.authoredAt = authoredAt;
        this.committedAt = committedAt;
        this.url = url == null ? "" : url;
    }
}
