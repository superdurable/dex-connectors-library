// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateOpportunityInput replaces selected fields of one opportunity. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateOpportunityInput {

    /** OpportunityID identifies the opportunity to change. */
    public final String opportunityId;

    /** ValueCents replaces the monetary value when present, including zero. */
    public final Long valueCents;

    /** StatusID replaces the opportunity stage when present. */
    public final String statusId;

    /** Construct the UpdateOpportunityInput value. */
    @JsonCreator
    public UpdateOpportunityInput(
            @JsonProperty("opportunityId") String opportunityId,
            @JsonProperty("valueCents") Long valueCents,
            @JsonProperty("statusId") String statusId) {
        this.opportunityId = opportunityId == null ? "" : opportunityId;
        this.valueCents = valueCents;
        this.statusId = statusId;
    }
}
