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

/** MergedPullRequest is one merged pull request with bounded text. */
public final class MergedPullRequest {
    /** Number is the pull request number within its repository. */
    public final long number;
    /** Title is the trimmed pull request title, bounded to 1024 bytes. */
    public final String title;
    /** Body is the beginning of the pull request body, bounded by the maxPullRequestBodyCharacters configuration field. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String body;
    /** BodyTruncated reports that Body omits the end of the pull request body. */
    public final boolean bodyTruncated;
    /** URL is the pull request's GitHub web URL, or empty when GitHub returns an unsafe URL. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** AuthorLogin is the author's GitHub login, or empty when GitHub omits the author. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorLogin;
    /** MergedAt is the merge time in UTC. */
    public final Rfc3339NanoTimestamp mergedAt;
    /** Labels holds up to 100 non-empty label names, each bounded to 256 bytes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;

    /** Construct the typed value. */
    @JsonCreator
    public MergedPullRequest(
            @JsonProperty("number") long number,
            @JsonProperty("title") String title,
            @JsonProperty("body") String body,
            @JsonProperty("bodyTruncated") boolean bodyTruncated,
            @JsonProperty("url") String url,
            @JsonProperty("authorLogin") String authorLogin,
            @JsonProperty("mergedAt") Rfc3339NanoTimestamp mergedAt,
            @JsonProperty("labels") List<String> labels) {
        this.number = number;
        this.title = title == null ? "" : title;
        this.body = body == null ? "" : body;
        this.bodyTruncated = bodyTruncated;
        this.url = url == null ? "" : url;
        this.authorLogin = authorLogin == null ? "" : authorLogin;
        this.mergedAt = mergedAt;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
    }
}
