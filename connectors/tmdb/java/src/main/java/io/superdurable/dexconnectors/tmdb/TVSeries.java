// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public TMDB fields for one TVSeries record. */
public final class TVSeries {
    /** Stable TMDB identifier. */
    @JsonProperty("id")
    public final long id;

    /** Series name. */
    @JsonProperty("name")
    public final String name;

    /** Summary. */
    @JsonProperty("overview")
    public final String overview;

    /** First air date. */
    @JsonProperty("first_air_date")
    public final String firstAirDate;

    /** Create a TVSeries value. */
    @JsonCreator
    public TVSeries(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("overview") String overview,
            @JsonProperty("first_air_date") String firstAirDate) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.overview = overview == null ? "" : overview;
        this.firstAirDate = firstAirDate == null ? "" : firstAirDate;
    }
}
