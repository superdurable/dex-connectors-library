// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** Candidates returned by Amap. */
public final class GeocodeAddressOutput {
    /** Matched candidates in provider order. An empty list indicates no matches. */
    public final List<GeocodedLocation> locations;

    /** Construct the GeocodeAddressOutput wire value. */
    @JsonCreator
    public GeocodeAddressOutput(@JsonProperty("locations") List<GeocodedLocation> locations) {
        this.locations = locations;
    }
}
