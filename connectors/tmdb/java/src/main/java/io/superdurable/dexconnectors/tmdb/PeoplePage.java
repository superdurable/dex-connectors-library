// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One TMDB page of Person results. */
public final class PeoplePage {
    /** Returned page number. */
    @JsonProperty("page")
    public final long page;

    /** Total matching pages. */
    @JsonProperty("total_pages")
    public final long totalPages;

    /** Total matching records. */
    @JsonProperty("total_results")
    public final long totalResults;

    /** Ordered matches on this page. */
    @JsonProperty("results")
    public final List<Person> results;

    /** Create a PeoplePage value. */
    @JsonCreator
    public PeoplePage(
            @JsonProperty("page") long page,
            @JsonProperty("total_pages") long totalPages,
            @JsonProperty("total_results") long totalResults,
            @JsonProperty("results") List<Person> results) {
        this.page = page;
        this.totalPages = totalPages;
        this.totalResults = totalResults;
        this.results =
                results == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(results));
    }
}
