// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Request for the getTV query. */
public final class GetTVInput {
    /** Positive TMDB resource identifier. */
    @JsonProperty("id")
    public final long id;

    /** Create a GetTVInput value. */
    @JsonCreator
    public GetTVInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
