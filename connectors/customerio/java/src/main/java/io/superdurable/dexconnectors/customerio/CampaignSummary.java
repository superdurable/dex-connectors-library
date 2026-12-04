// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CampaignSummary contains the stable public identity and status of one automation. */
public final class CampaignSummary {
    /** ID is the Customer.io campaign ID. */
    public final long id;

    /** Name is the automation name. */
    public final String name;

    /** Active indicates that the automation is enabled. */
    public final boolean active;

    /** State is the provider's automation lifecycle state. */
    public final String state;

    /** Construct the CampaignSummary value. */
    @JsonCreator
    public CampaignSummary(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("active") boolean active,
            @JsonProperty("state") String state) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.active = active;
        this.state = state == null ? "" : state;
    }
}
