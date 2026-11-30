// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.getui;

import com.fasterxml.jackson.annotation.*;

/** Aggregate push totals for one historical date. */
public final class GetDailyPushReportOutput {
    /** Requested YYYY-MM-DD date. */
    public final String date;

    /** Number of push requests. */
    public final long requestCount;

    /** Number eligible for delivery. */
    public final long eligibleMessageCount;

    /** Number sent. */
    public final long sentCount;

    /** Number received. */
    public final long receivedCount;

    /** Number displayed, or -1 when unavailable. */
    public final long displayedCount;

    /** Number clicked. */
    public final long clickedCount;

    /** Construct a daily push report. */
    @JsonCreator
    public GetDailyPushReportOutput(
            @JsonProperty("date") String date,
            @JsonProperty("requestCount") long requestCount,
            @JsonProperty("eligibleMessageCount") long eligibleMessageCount,
            @JsonProperty("sentCount") long sentCount,
            @JsonProperty("receivedCount") long receivedCount,
            @JsonProperty("displayedCount") long displayedCount,
            @JsonProperty("clickedCount") long clickedCount) {
        this.date = date;
        this.requestCount = requestCount;
        this.eligibleMessageCount = eligibleMessageCount;
        this.sentCount = sentCount;
        this.receivedCount = receivedCount;
        this.displayedCount = displayedCount;
        this.clickedCount = clickedCount;
    }
}
