// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CampaignMetrics contains the provider's numeric series for one campaign. */
public final class CampaignMetrics {
    /** CampaignID identifies the requested automation. */
    public final long campaignId;

    /** Series maps provider metric names to counts in the requested increments. */
    public final Map<String, List<Long>> series;

    /** Construct the CampaignMetrics value. */
    @JsonCreator
    public CampaignMetrics(
            @JsonProperty("campaignId") long campaignId,
            @JsonProperty("series") Map<String, List<Long>> series) {
        this.campaignId = campaignId;
        this.series = series == null ? Collections.emptyMap() : series;
    }
}
