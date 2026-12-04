// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** ListCommitsInput selects one page of commits within a time window, optionally from one ref and path. */
public final class ListCommitsInput {
    /** Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored. */
    public final String owner;
    /** Repository is the repository name without its owner, such as hello-world. */
    public final String repository;
    /** Since is the window start. GitHub receives it as since, in UTC with second precision. */
    public final Rfc3339NanoTimestamp since;
    /** Until is the window end and must be after Since. GitHub receives it as until, in UTC with second precision. */
    public final Rfc3339NanoTimestamp until;
    /** Path limits commits to those that changed one file or directory path. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String path;
    /** Ref is a branch, tag, or commit SHA. Empty selects the repository default branch. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String ref;
    /** `page_size` is 1 through 100. Zero selects 30. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;
    /** Page is one-based. Zero selects 1. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the typed value. */
    @JsonCreator
    public ListCommitsInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("since") Rfc3339NanoTimestamp since,
            @JsonProperty("until") Rfc3339NanoTimestamp until,
            @JsonProperty("path") String path,
            @JsonProperty("ref") String ref,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.since = since;
        this.until = until;
        this.path = path == null ? "" : path;
        this.ref = ref == null ? "" : ref;
        this.pageSize = pageSize;
        this.page = page;
    }
}
