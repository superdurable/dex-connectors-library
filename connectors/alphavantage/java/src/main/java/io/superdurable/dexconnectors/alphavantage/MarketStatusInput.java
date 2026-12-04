// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** MarketStatusInput optionally filters global trading venues by region. */
public final class MarketStatusInput {
    /** Region is an exact provider region name; blank returns all venues. */
    public final String region;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param region Region is an exact provider region name; blank returns all venues.
     */
    @JsonCreator
    public MarketStatusInput(@JsonProperty("region") String region) {
        this.region = region == null ? "" : region;
    }
}
