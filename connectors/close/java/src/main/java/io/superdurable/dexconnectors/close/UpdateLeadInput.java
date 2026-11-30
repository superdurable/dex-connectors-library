// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/**
 * UpdateLeadInput replaces selected fields on one lead; omitted pointers preserve existing values.
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateLeadInput {

    /** LeadID identifies the Close lead to change. */
    public final String leadId;

    /** Name replaces the lead's name when present. */
    public final String name;

    /** Description replaces the lead's description when present; empty clears it. */
    public final String description;

    /** Construct the UpdateLeadInput value. */
    @JsonCreator
    public UpdateLeadInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("name") String name,
            @JsonProperty("description") String description) {
        this.leadId = leadId == null ? "" : leadId;
        this.name = name;
        this.description = description;
    }
}
