// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Request for the getPerson query. */
public final class GetPersonInput {
    /** Positive TMDB resource identifier. */
    @JsonProperty("id")
    public final long id;

    /** Create a GetPersonInput value. */
    @JsonCreator
    public GetPersonInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
