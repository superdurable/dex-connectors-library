// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A single bounded page of GitHub releases. */
public final class ListReleasesInput {
    /** GitHub login that owns the repository. */
    public final String owner;
    /** Repository name without the owner. */
    public final String repository;
    /** One-based page number. Zero selects the first page. */
    public final long page;
    /** Number of entries per page, between 1 and 100. Zero selects 30. */
    public final long pageSize;
    /** Unicode characters retained in a release body, up to 16,384. Zero selects 4,000. */
    public final long maxBodyCharacters;

    /** Construct the typed value. */
    @JsonCreator
    public ListReleasesInput(
            @JsonProperty("owner") String owner,
            @JsonProperty("repository") String repository,
            @JsonProperty("page") long page,
            @JsonProperty("pageSize") long pageSize,
            @JsonProperty("maxBodyCharacters") long maxBodyCharacters) {
        this.owner = owner == null ? "" : owner;
        this.repository = repository == null ? "" : repository;
        this.page = page;
        this.pageSize = pageSize;
        this.maxBodyCharacters = maxBodyCharacters;
    }
}
