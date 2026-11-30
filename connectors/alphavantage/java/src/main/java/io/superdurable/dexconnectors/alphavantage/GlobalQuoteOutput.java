// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** GlobalQuoteOutput contains the latest provider quote for one equity. */
public final class GlobalQuoteOutput {
    /** Symbol is the provider's ticker. */
    public final String symbol;

    /** Price is the decimal price string from Alpha Vantage. */
    public final String price;

    /** LatestTradingDay is the quote's YYYY-MM-DD trading date. */
    public final String latestTradingDay;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param symbol Symbol is the provider's ticker.
     * @param price Price is the decimal price string from Alpha Vantage.
     * @param latestTradingDay LatestTradingDay is the quote's YYYY-MM-DD trading date.
     */
    @JsonCreator
    public GlobalQuoteOutput(
            @JsonProperty("symbol") String symbol,
            @JsonProperty("price") String price,
            @JsonProperty("latestTradingDay") String latestTradingDay) {
        this.symbol = symbol == null ? "" : symbol;
        this.price = price == null ? "" : price;
        this.latestTradingDay = latestTradingDay == null ? "" : latestTradingDay;
    }
}
