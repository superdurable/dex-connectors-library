// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteOpportunityInput identifies one opportunity to remove. */
public final class DeleteOpportunityInput {
    /** OpportunityID identifies the opportunity to remove. */
    public final String opportunityId;

    /** Construct the DeleteOpportunityInput value. */
    @JsonCreator
    public DeleteOpportunityInput(@JsonProperty("opportunityId") String opportunityId) {
        this.opportunityId = opportunityId == null ? "" : opportunityId;
    }
}
