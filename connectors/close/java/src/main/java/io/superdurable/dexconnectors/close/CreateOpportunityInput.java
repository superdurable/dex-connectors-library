// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateOpportunityInput supplies fields for a new opportunity. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateOpportunityInput {
    /** LeadID identifies an existing lead. */
    public final String leadId;

    /** ValueCents is optional monetary value in cents; a present zero sets a zero-value deal. */
    public final Long valueCents;

    /** StatusID optionally selects an opportunity stage; blank uses Close's first status. */
    public final String statusId;

    /** ValuePeriod is one_time, monthly, or annual; blank uses one_time. */
    public final String valuePeriod;

    /** Construct the CreateOpportunityInput value. */
    @JsonCreator
    public CreateOpportunityInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("valueCents") Long valueCents,
            @JsonProperty("statusId") String statusId,
            @JsonProperty("valuePeriod") String valuePeriod) {
        this.leadId = leadId == null ? "" : leadId;
        this.valueCents = valueCents;
        this.statusId = statusId;
        this.valuePeriod = valuePeriod;
    }
}
