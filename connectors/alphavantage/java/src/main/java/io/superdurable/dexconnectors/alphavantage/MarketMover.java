// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** MarketMover contains a US ticker's most recent price. */
public final class MarketMover {
    /** Ticker is the stock ticker. */
    public final String ticker;

    /** Price is its decimal price string. */
    public final String price;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param ticker Ticker is the stock ticker.
     * @param price Price is its decimal price string.
     */
    @JsonCreator
    public MarketMover(@JsonProperty("ticker") String ticker, @JsonProperty("price") String price) {
        this.ticker = ticker == null ? "" : ticker;
        this.price = price == null ? "" : price;
    }
}
