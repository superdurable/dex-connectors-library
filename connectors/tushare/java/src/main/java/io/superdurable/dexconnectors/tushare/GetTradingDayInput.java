// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.annotation.*;

/** Input to the getTradingDay query. */
public final class GetTradingDayInput {
    /** Exchange identifier, SSE, SZSE, or BSE. */
    public final String exchange;

    /** Gregorian calendar date in YYYYMMDD format. */
    public final String date;

    /** Construct the GetTradingDayInput wire value. */
    @JsonCreator
    public GetTradingDayInput(
            @JsonProperty("exchange") String exchange, @JsonProperty("date") String date) {
        this.exchange = exchange;
        this.date = date == null ? "" : date;
    }
}
