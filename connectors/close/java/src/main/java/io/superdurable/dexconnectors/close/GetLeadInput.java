// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetLeadInput identifies one Close lead. */
public final class GetLeadInput {
    /** LeadID is the Close lead_ identifier. */
    public final String leadId;

    /** Construct the GetLeadInput value. */
    @JsonCreator
    public GetLeadInput(@JsonProperty("leadId") String leadId) {
        this.leadId = leadId == null ? "" : leadId;
    }
}
