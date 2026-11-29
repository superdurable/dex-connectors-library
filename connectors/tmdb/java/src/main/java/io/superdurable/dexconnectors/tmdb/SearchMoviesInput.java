// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Request for the searchMovies query. */
public final class SearchMoviesInput {
    /** Search text. */
    @JsonProperty("query")
    public final String query;

    /** One-based page up to 500, or zero for the provider default. */
    @JsonProperty("page")
    public final long page;

    /** Create a SearchMoviesInput value. */
    @JsonCreator
    public SearchMoviesInput(@JsonProperty("query") String query, @JsonProperty("page") long page) {
        this.query = query == null ? "" : query;
        this.page = page;
    }
}
