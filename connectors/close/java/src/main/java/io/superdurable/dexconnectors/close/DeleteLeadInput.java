// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteLeadInput identifies one lead to remove. */
public final class DeleteLeadInput {
    /** LeadID identifies the Close lead and its child records. */
    public final String leadId;

    /** Construct the DeleteLeadInput value. */
    @JsonCreator
    public DeleteLeadInput(@JsonProperty("leadId") String leadId) {
        this.leadId = leadId == null ? "" : leadId;
    }
}
