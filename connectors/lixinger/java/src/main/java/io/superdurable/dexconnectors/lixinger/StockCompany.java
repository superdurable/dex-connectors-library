// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One published company listing. */
public final class StockCompany {
    /** Six-digit A-share stock code. */
    public final String stockCode;

    /** Company listing name. */
    public final String name;

    /** Exchange code: sh, sz or bj. */
    public final String exchange;

    /** Provider listing status, blank when absent. */
    public final String listingStatus;

    /** Construct the value passed through Dex. */
    @JsonCreator
    public StockCompany(
            @JsonProperty("stockCode") String stockCode,
            @JsonProperty("name") String name,
            @JsonProperty("exchange") String exchange,
            @JsonProperty("listingStatus") String listingStatus) {
        this.stockCode = stockCode;
        this.name = name;
        this.exchange = exchange;
        this.listingStatus = listingStatus;
    }
}
