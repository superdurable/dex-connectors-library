// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** MarketMoversOutput contains the provider's top US ticker lists. */
public final class MarketMoversOutput {
    /** LastUpdated is the provider's update timestamp. */
    public final String lastUpdated;

    /** TopGainers lists rising tickers. */
    public final List<MarketMover> topGainers;

    /** TopLosers lists falling tickers. */
    public final List<MarketMover> topLosers;

    /** MostActivelyTraded lists high-volume tickers. */
    public final List<MarketMover> mostActivelyTraded;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param lastUpdated LastUpdated is the provider's update timestamp.
     * @param topGainers TopGainers lists rising tickers.
     * @param topLosers TopLosers lists falling tickers.
     * @param mostActivelyTraded MostActivelyTraded lists high-volume tickers.
     */
    @JsonCreator
    public MarketMoversOutput(
            @JsonProperty("lastUpdated") String lastUpdated,
            @JsonProperty("topGainers") List<MarketMover> topGainers,
            @JsonProperty("topLosers") List<MarketMover> topLosers,
            @JsonProperty("mostActivelyTraded") List<MarketMover> mostActivelyTraded) {
        this.lastUpdated = lastUpdated == null ? "" : lastUpdated;
        this.topGainers = topGainers;
        this.topLosers = topLosers;
        this.mostActivelyTraded = mostActivelyTraded;
    }
}
