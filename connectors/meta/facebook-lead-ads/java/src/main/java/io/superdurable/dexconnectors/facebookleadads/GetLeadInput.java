// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.facebookleadads;

import com.fasterxml.jackson.annotation.*;

/** GetLeadInput selects one Meta lead. */
public final class GetLeadInput {
    /** LeadID is the numeric ID from a leadgen webhook or Ads Manager. */
    @JsonProperty("leadId")
    public final String leadId;

    /** Construct GetLeadInput from its wire fields. */
    @JsonCreator
    public GetLeadInput(@JsonProperty("leadId") String leadId) {
        this.leadId = leadId == null ? "" : leadId;
    }
}
