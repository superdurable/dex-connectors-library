// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** SymbolMatch identifies a symbol returned by Alpha Vantage. */
public final class SymbolMatch {
    /** Symbol is the provider ticker. */
    public final String symbol;

    /** Name is the company or fund name. */
    public final String name;

    /** Region names the market region. */
    public final String region;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param symbol Symbol is the provider ticker.
     * @param name Name is the company or fund name.
     * @param region Region names the market region.
     */
    @JsonCreator
    public SymbolMatch(
            @JsonProperty("symbol") String symbol,
            @JsonProperty("name") String name,
            @JsonProperty("region") String region) {
        this.symbol = symbol == null ? "" : symbol;
        this.name = name == null ? "" : name;
        this.region = region == null ? "" : region;
    }
}
