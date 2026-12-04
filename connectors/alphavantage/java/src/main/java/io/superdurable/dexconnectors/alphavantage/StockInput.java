// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** StockInput selects one equity symbol such as IBM. */
public final class StockInput {
    /** Symbol is the provider equity ticker; dots and hyphens support global symbols. */
    public final String symbol;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param symbol Symbol is the provider equity ticker; dots and hyphens support global symbols.
     */
    @JsonCreator
    public StockInput(@JsonProperty("symbol") String symbol) {
        this.symbol = symbol == null ? "" : symbol;
    }
}
