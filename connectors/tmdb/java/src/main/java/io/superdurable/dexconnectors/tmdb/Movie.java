// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public TMDB fields for one Movie record. */
public final class Movie {
    /** Stable TMDB identifier. */
    @JsonProperty("id")
    public final long id;

    /** Title. */
    @JsonProperty("title")
    public final String title;

    /** Summary. */
    @JsonProperty("overview")
    public final String overview;

    /** Release date. */
    @JsonProperty("release_date")
    public final String releaseDate;

    /** Create a Movie value. */
    @JsonCreator
    public Movie(
            @JsonProperty("id") long id,
            @JsonProperty("title") String title,
            @JsonProperty("overview") String overview,
            @JsonProperty("release_date") String releaseDate) {
        this.id = id;
        this.title = title == null ? "" : title;
        this.overview = overview == null ? "" : overview;
        this.releaseDate = releaseDate == null ? "" : releaseDate;
    }
}
