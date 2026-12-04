// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.maps;

import com.fasterxml.jackson.annotation.*;

/** Best BD-09 location and its precision measures. */
public final class GeocodeAddressOutput {
    /** East-west coordinate in degrees. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize(using = CoordinateSerializer.class)
    public final double longitude;

    /** North-south coordinate in degrees. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize(using = CoordinateSerializer.class)
    public final double latitude;

    /** Whether the provider reports an exact location. */
    public final boolean precise;

    /** Absolute precision score, from zero to 100. */
    public final int confidence;

    /** Address understanding score, from zero to 100. */
    public final int comprehension;

    /** Provider match-precision label. */
    public final String level;

    /** Construct the GeocodeAddressOutput wire value. */
    @JsonCreator
    public GeocodeAddressOutput(
            @JsonProperty("longitude") double longitude,
            @JsonProperty("latitude") double latitude,
            @JsonProperty("precise") boolean precise,
            @JsonProperty("confidence") int confidence,
            @JsonProperty("comprehension") int comprehension,
            @JsonProperty("level") String level) {
        this.longitude = longitude;
        this.latitude = latitude;
        this.precise = precise;
        this.confidence = confidence;
        this.comprehension = comprehension;
        this.level = level == null ? "" : level;
    }
}
