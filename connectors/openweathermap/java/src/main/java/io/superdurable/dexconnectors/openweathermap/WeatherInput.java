// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.annotation.*;

/** Coordinates and temperature units for OpenWeatherMap. */
public final class WeatherInput {
    /** Degrees north, from −90 through 90. */
    public final double latitude;

    /** Degrees east, from −180 through 180. */
    public final double longitude;

    /** Standard, metric or imperial units. Blank selects standard. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String units;

    /** Create the typed weather value. */
    @JsonCreator
    public WeatherInput(
            @JsonProperty("latitude") double latitude,
            @JsonProperty("longitude") double longitude,
            @JsonProperty("units") String units) {
        this.latitude = latitude;
        this.longitude = longitude;
        this.units = units == null ? "" : units;
    }
}
