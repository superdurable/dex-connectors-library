// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** ListPullRequestFilesInput selects one page of files changed by one pull request. */
public final class ListPullRequestFilesInput {
    /** Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored. */
    public final String owner;
    /** Repository is the repository name without its owner, such as hello-world. */
    public final String repository;
    /** Number is the positive pull request number. */
    public final long number;
    /** `page_size` is 1 through 100. Zero selects 50. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;
    /** Page is one-based. Zero selects 1. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the typed value. */
    @JsonCreator
    public ListPullRequestFilesInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("number") long number,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.number = number;
        this.pageSize = pageSize;
        this.page = page;
    }
}
