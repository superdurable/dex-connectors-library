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

/** ListIssuesInput selects one page of a repository's issues, newest created first. */
public final class ListIssuesInput {
    /** Owner is the GitHub login that owns the repository. Surrounding whitespace is ignored. */
    public final String owner;
    /** Repository is the repository name without its owner, such as hello-world. */
    public final String repository;
    /** State is open, closed, or all. Empty selects open. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String state;
    /** Labels keeps only issues that carry every listed label name. A name cannot contain a comma, because GitHub receives the list comma-separated. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<String> labels;
    /** Creator keeps only issues opened by this GitHub login. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String creator;
    /** UpdatedSince keeps only issues updated at or after this time. GitHub receives it in UTC with second precision. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp updatedSince;
    /** `page_size` is 1 through 100. Zero selects 30. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;
    /** Page is one-based. Zero selects 1. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;
    /** MaxBodyCharacters bounds each issue body to 1 through 16384 Unicode characters. Zero selects 4000. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long maxBodyCharacters;

    /** Construct the typed value. */
    @JsonCreator
    public ListIssuesInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("state") String state,
            @JsonProperty("labels") List<String> labels,
            @JsonProperty("creator") String creator,
            @JsonProperty("updatedSince") Rfc3339NanoTimestamp updatedSince,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("page") long page,
            @JsonProperty("maxBodyCharacters") long maxBodyCharacters) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.state = state == null ? "" : state;
        this.labels = labels == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(labels));
        this.creator = creator == null ? "" : creator;
        this.updatedSince = updatedSince;
        this.pageSize = pageSize;
        this.page = page;
        this.maxBodyCharacters = maxBodyCharacters;
    }
}
