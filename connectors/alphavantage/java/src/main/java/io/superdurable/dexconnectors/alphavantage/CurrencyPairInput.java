// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** CurrencyPairInput identifies a fiat or crypto currency pair. */
public final class CurrencyPairInput {
    /** FromCurrency is the three-letter source currency code. */
    public final String fromCurrency;

    /** ToCurrency is the three-letter destination currency code. */
    public final String toCurrency;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param fromCurrency FromCurrency is the three-letter source currency code.
     * @param toCurrency ToCurrency is the three-letter destination currency code.
     */
    @JsonCreator
    public CurrencyPairInput(
            @JsonProperty("fromCurrency") String fromCurrency,
            @JsonProperty("toCurrency") String toCurrency) {
        this.fromCurrency = fromCurrency == null ? "" : fromCurrency;
        this.toCurrency = toCurrency == null ? "" : toCurrency;
    }
}
