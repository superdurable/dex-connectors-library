// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** ListMergedPullRequestsInput selects one page of pull requests merged within an inclusive time window. */
public final class ListMergedPullRequestsInput {
    /** Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored. */
    public final String owner;
    /** Repository is the repository name without its owner, such as hello-world. */
    public final String repository;
    /** MergedAfter is the inclusive window start. GitHub search receives it in UTC with second precision. */
    public final Rfc3339NanoTimestamp mergedAfter;
    /** MergedBefore is the inclusive window end and must be after MergedAfter. GitHub search receives it in UTC with second precision. */
    public final Rfc3339NanoTimestamp mergedBefore;
    /** `page_size` is 1 through 100. Zero selects 30. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;
    /** Page is one-based. Zero selects 1. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the typed value. */
    @JsonCreator
    public ListMergedPullRequestsInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("mergedAfter") Rfc3339NanoTimestamp mergedAfter,
            @JsonProperty("mergedBefore") Rfc3339NanoTimestamp mergedBefore,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.mergedAfter = mergedAfter;
        this.mergedBefore = mergedBefore;
        this.pageSize = pageSize;
        this.page = page;
    }
}
