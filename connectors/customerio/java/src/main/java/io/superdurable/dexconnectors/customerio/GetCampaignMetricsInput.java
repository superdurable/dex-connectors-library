// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetCampaignMetricsInput selects a UTC metrics window and increment. */
public final class GetCampaignMetricsInput {
    /** CampaignID is the positive automation ID. */
    public final long campaignId;

    /** StartUnix is the inclusive UTC start time in Unix seconds. */
    public final long startUnix;

    /** EndUnix is the UTC end time in Unix seconds. */
    public final long endUnix;

    /** Resolution is hours, days, weeks, or months. */
    public final String resolution;

    /** Construct the GetCampaignMetricsInput value. */
    @JsonCreator
    public GetCampaignMetricsInput(
            @JsonProperty("campaignId") long campaignId,
            @JsonProperty("startUnix") long startUnix,
            @JsonProperty("endUnix") long endUnix,
            @JsonProperty("resolution") String resolution) {
        this.campaignId = campaignId;
        this.startUnix = startUnix;
        this.endUnix = endUnix;
        this.resolution = resolution == null ? "" : resolution;
    }
}
