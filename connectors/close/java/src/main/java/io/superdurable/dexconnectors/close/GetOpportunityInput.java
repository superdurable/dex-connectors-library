// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetOpportunityInput identifies a single Close opportunity. */
public final class GetOpportunityInput {
    /** OpportunityID is the Close oppo_ identifier. */
    public final String opportunityId;

    /** Construct the GetOpportunityInput value. */
    @JsonCreator
    public GetOpportunityInput(@JsonProperty("opportunityId") String opportunityId) {
        this.opportunityId = opportunityId == null ? "" : opportunityId;
    }
}
