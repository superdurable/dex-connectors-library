// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetCampaignInput identifies an automation by its positive ID. */
public final class GetCampaignInput {
    /** CampaignID is the integer shown in the automation URL. */
    public final long campaignId;

    /** Construct the GetCampaignInput value. */
    @JsonCreator
    public GetCampaignInput(@JsonProperty("campaignId") long campaignId) {
        this.campaignId = campaignId;
    }
}
