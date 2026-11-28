// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.amap;

import com.fasterxml.jackson.annotation.*;

/** Address and optional city selector. */
public final class GeocodeAddressInput {
    /** Street address to geocode. */
    public final String address;

    /** Optional city name or provider city selector. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String city;

    /** Construct the GeocodeAddressInput wire value. */
    @JsonCreator
    public GeocodeAddressInput(
            @JsonProperty("address") String address, @JsonProperty("city") String city) {
        this.address = address == null ? "" : address;
        this.city = city == null ? "" : city;
    }
}
