// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedLead confirms that a lead is absent after deletion. */
public final class DeletedLead {
    /** LeadID identifies the absent lead. */
    public final String leadId;

    /** Construct the DeletedLead value. */
    @JsonCreator
    public DeletedLead(@JsonProperty("leadId") String leadId) {
        this.leadId = leadId == null ? "" : leadId;
    }
}
