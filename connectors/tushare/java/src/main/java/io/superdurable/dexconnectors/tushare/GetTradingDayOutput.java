// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.annotation.*;

/** Trading status for the requested exchange and date. */
public final class GetTradingDayOutput {
    /** Exchange identifier. */
    public final String exchange;

    /** Requested date in YYYYMMDD format. */
    public final String date;

    /** Whether the exchange traded on this date. */
    public final boolean isOpen;

    /** Previous trading date, or an empty string if unavailable. */
    public final String previousTradingDate;

    /** Restore a trading calendar result from Dex. */
    @JsonCreator
    public GetTradingDayOutput(
            @JsonProperty("exchange") String exchange,
            @JsonProperty("date") String date,
            @JsonProperty("isOpen") boolean isOpen,
            @JsonProperty("previousTradingDate") String previousTradingDate) {
        this.exchange = exchange;
        this.date = date;
        this.isOpen = isOpen;
        this.previousTradingDate = previousTradingDate;
    }
}
