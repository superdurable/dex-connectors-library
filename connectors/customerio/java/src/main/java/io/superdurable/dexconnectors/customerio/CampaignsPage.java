// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CampaignsPage contains all automations returned by the App API. */
public final class CampaignsPage {
    /** Campaigns are the returned automations in provider order. */
    public final List<CampaignSummary> campaigns;

    /** Construct the CampaignsPage value. */
    @JsonCreator
    public CampaignsPage(@JsonProperty("campaigns") List<CampaignSummary> campaigns) {
        this.campaigns = campaigns == null ? Collections.emptyList() : campaigns;
    }
}
