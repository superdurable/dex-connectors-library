// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** MarketMoversInput optionally limits each returned ticker list. */
public final class MarketMoversInput {
    /** Limit is the number of tickers per list, 1 to 20; zero returns all provider entries. */
    public final long limit;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param limit Limit is the number of tickers per list, 1 to 20; zero returns all provider
     *     entries.
     */
    @JsonCreator
    public MarketMoversInput(@JsonProperty("limit") long limit) {
        this.limit = limit;
    }
}
