// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.annotation.*;

/** Current weather at the requested coordinates. */
public final class CurrentWeatherOutput {
    /** Provider location name. */
    public final String city;

    /** Current temperature in the requested units. */
    public final double temperature;

    /** First reported weather condition. */
    public final String description;

    /** Create the typed weather value. */
    @JsonCreator
    public CurrentWeatherOutput(
            @JsonProperty("city") String city,
            @JsonProperty("temperature") double temperature,
            @JsonProperty("description") String description) {
        this.city = city == null ? "" : city;
        this.temperature = temperature;
        this.description = description == null ? "" : description;
    }
}
