// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tmdb;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Public TMDB fields for one Person record. */
public final class Person {
    /** Stable TMDB identifier. */
    @JsonProperty("id")
    public final long id;

    /** Public display name. */
    @JsonProperty("name")
    public final String name;

    /** Primary department. */
    @JsonProperty("known_for_department")
    public final String knownForDepartment;

    /** Public biography. */
    @JsonProperty("biography")
    public final String biography;

    /** Create a Person value. */
    @JsonCreator
    public Person(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("known_for_department") String knownForDepartment,
            @JsonProperty("biography") String biography) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.knownForDepartment = knownForDepartment == null ? "" : knownForDepartment;
        this.biography = biography == null ? "" : biography;
    }
}
