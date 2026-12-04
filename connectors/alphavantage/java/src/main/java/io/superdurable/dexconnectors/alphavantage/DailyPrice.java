// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

/** DailyPrice is one raw daily OHLCV record. */
public final class DailyPrice {
    /** Date is the YYYY-MM-DD trading date. */
    public final String date;

    /** Open is the raw opening price decimal string. */
    public final String open;

    /** High is the raw daily high decimal string. */
    public final String high;

    /** Low is the raw daily low decimal string. */
    public final String low;

    /** Close is the raw closing price decimal string. */
    public final String close;

    /** Volume is the traded share count string. */
    public final String volume;

    /**
     * Restore the declared fields from the Dex payload.
     *
     * @param date Date is the YYYY-MM-DD trading date.
     * @param open Open is the raw opening price decimal string.
     * @param high High is the raw daily high decimal string.
     * @param low Low is the raw daily low decimal string.
     * @param close Close is the raw closing price decimal string.
     * @param volume Volume is the traded share count string.
     */
    @JsonCreator
    public DailyPrice(
            @JsonProperty("date") String date,
            @JsonProperty("open") String open,
            @JsonProperty("high") String high,
            @JsonProperty("low") String low,
            @JsonProperty("close") String close,
            @JsonProperty("volume") String volume) {
        this.date = date == null ? "" : date;
        this.open = open == null ? "" : open;
        this.high = high == null ? "" : high;
        this.low = low == null ? "" : low;
        this.close = close == null ? "" : close;
        this.volume = volume == null ? "" : volume;
    }
}
