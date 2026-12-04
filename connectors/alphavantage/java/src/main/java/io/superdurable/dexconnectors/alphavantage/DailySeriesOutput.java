// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** DailySeriesOutput contains up to the provider's compact 100 daily points. */
public final class DailySeriesOutput {
    /** Symbol is the requested equity ticker. */
    public final String symbol;

    /** Days are newest first. */
    public final List<DailyPrice> days;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param symbol Symbol is the requested equity ticker.
     * @param days Days are newest first.
     */
    @JsonCreator
    public DailySeriesOutput(
            @JsonProperty("symbol") String symbol, @JsonProperty("days") List<DailyPrice> days) {
        this.symbol = symbol == null ? "" : symbol;
        this.days = days;
    }
}
