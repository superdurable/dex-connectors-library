// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** Opportunity identifies a Close deal and its monetary value in cents. */
public final class Opportunity {
    /** ID is the provider-assigned opportunity identifier. */
    public final String id;

    /** LeadID identifies the lead that owns the opportunity. */
    public final String leadId;

    /** ValueCents is the optional monetary value in the organization's currency, in cents. */
    public final Long valueCents;

    /** StatusID identifies the current opportunity stage. */
    public final String statusId;

    /** Construct the Opportunity value. */
    @JsonCreator
    public Opportunity(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("valueCents") Long valueCents,
            @JsonProperty("statusId") String statusId) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.valueCents = valueCents;
        this.statusId = statusId == null ? "" : statusId;
    }
}
