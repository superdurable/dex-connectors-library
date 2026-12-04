// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Request for the getMovie query. */
public final class GetMovieInput {
    /** Positive TMDB resource identifier. */
    @JsonProperty("id")
    public final long id;

    /** Create a GetMovieInput value. */
    @JsonCreator
    public GetMovieInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
