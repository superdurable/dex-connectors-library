// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** TradingMarket identifies a venue's current open or closed state. */
public final class TradingMarket {
    /** MarketType is the venue asset class. */
    public final String marketType;

    /** Region is the venue's geographic market. */
    public final String region;

    /** PrimaryExchanges lists the venue exchanges. */
    public final String primaryExchanges;

    /** CurrentStatus is the provider's open or closed status. */
    public final String currentStatus;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param marketType MarketType is the venue asset class.
     * @param region Region is the venue's geographic market.
     * @param primaryExchanges PrimaryExchanges lists the venue exchanges.
     * @param currentStatus CurrentStatus is the provider's open or closed status.
     */
    @JsonCreator
    public TradingMarket(
            @JsonProperty("marketType") String marketType,
            @JsonProperty("region") String region,
            @JsonProperty("primaryExchanges") String primaryExchanges,
            @JsonProperty("currentStatus") String currentStatus) {
        this.marketType = marketType == null ? "" : marketType;
        this.region = region == null ? "" : region;
        this.primaryExchanges = primaryExchanges == null ? "" : primaryExchanges;
        this.currentStatus = currentStatus == null ? "" : currentStatus;
    }
}
