// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.annotation.*;

/** Daily aggregate activity counts for the mini app. */
public final class GetBehaviorSummaryOutput {
    /** Active users. */
    public final long activeUserCount;

    /** New users. */
    public final long newUserCount;

    /** Reported total users. */
    public final long totalUserCount;

    /** Mini app opens. */
    public final long openCount;

    /** Shares. */
    public final long shareCount;

    /** Construct the aggregate counts. */
    @JsonCreator
    public GetBehaviorSummaryOutput(
            @JsonProperty("activeUserCount") long activeUserCount,
            @JsonProperty("newUserCount") long newUserCount,
            @JsonProperty("totalUserCount") long totalUserCount,
            @JsonProperty("openCount") long openCount,
            @JsonProperty("shareCount") long shareCount) {
        this.activeUserCount = activeUserCount;
        this.newUserCount = newUserCount;
        this.totalUserCount = totalUserCount;
        this.openCount = openCount;
        this.shareCount = shareCount;
    }
}
