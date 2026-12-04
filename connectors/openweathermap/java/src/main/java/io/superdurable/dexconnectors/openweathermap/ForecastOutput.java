// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Five-day forecast for the requested coordinates. */
public final class ForecastOutput {
    /** Provider location name. */
    public final String city;

    /** Ordered forecast points, possibly empty. */
    public final List<ForecastEntry> entries;

    /** Create the typed weather value. */
    @JsonCreator
    public ForecastOutput(
            @JsonProperty("city") String city,
            @JsonProperty("entries") List<ForecastEntry> entries) {
        this.city = city == null ? "" : city;
        this.entries = Collections.unmodifiableList(new ArrayList<>(entries));
    }
}
