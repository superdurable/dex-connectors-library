// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.annotation.*;

/** A three-hour forecast point. */
public final class ForecastEntry {
    /** UTC Unix timestamp in seconds. */
    public final long timestamp;

    /** Temperature in the requested units. */
    public final double temperature;

    /** Create the typed weather value. */
    @JsonCreator
    public ForecastEntry(
            @JsonProperty("timestamp") long timestamp,
            @JsonProperty("temperature") double temperature) {
        this.timestamp = timestamp;
        this.temperature = temperature;
    }
}
