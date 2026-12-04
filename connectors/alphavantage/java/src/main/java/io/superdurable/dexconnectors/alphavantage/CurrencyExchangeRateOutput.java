// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** CurrencyExchangeRateOutput contains one provider exchange rate. */
public final class CurrencyExchangeRateOutput {
    /** FromCurrency is the source code. */
    public final String fromCurrency;

    /** ToCurrency is the destination code. */
    public final String toCurrency;

    /** Rate is the decimal exchange rate string. */
    public final String rate;

    /** LastRefreshed is the provider timestamp in its stated time zone. */
    public final String lastRefreshed;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param fromCurrency FromCurrency is the source code.
     * @param toCurrency ToCurrency is the destination code.
     * @param rate Rate is the decimal exchange rate string.
     * @param lastRefreshed LastRefreshed is the provider timestamp in its stated time zone.
     */
    @JsonCreator
    public CurrencyExchangeRateOutput(
            @JsonProperty("fromCurrency") String fromCurrency,
            @JsonProperty("toCurrency") String toCurrency,
            @JsonProperty("rate") String rate,
            @JsonProperty("lastRefreshed") String lastRefreshed) {
        this.fromCurrency = fromCurrency == null ? "" : fromCurrency;
        this.toCurrency = toCurrency == null ? "" : toCurrency;
        this.rate = rate == null ? "" : rate;
        this.lastRefreshed = lastRefreshed == null ? "" : lastRefreshed;
    }
}
