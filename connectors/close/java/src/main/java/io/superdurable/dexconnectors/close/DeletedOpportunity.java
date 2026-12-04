// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedOpportunity confirms that an opportunity is absent. */
public final class DeletedOpportunity {
    /** OpportunityID identifies the absent opportunity. */
    public final String opportunityId;

    /** Construct the DeletedOpportunity value. */
    @JsonCreator
    public DeletedOpportunity(@JsonProperty("opportunityId") String opportunityId) {
        this.opportunityId = opportunityId == null ? "" : opportunityId;
    }
}
