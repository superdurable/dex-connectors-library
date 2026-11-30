// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** MarketStatusOutput contains current global trading venue states. */
public final class MarketStatusOutput {
    /** Markets lists the provider venues. */
    public final List<TradingMarket> markets;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param markets Markets lists the provider venues.
     */
    @JsonCreator
    public MarketStatusOutput(@JsonProperty("markets") List<TradingMarket> markets) {
        this.markets = markets;
    }
}
