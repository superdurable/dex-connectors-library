// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateProjectInput {
    /** Identifies the owning Harvest client. */
    public final long clientId;

    /** Nonempty project name. */
    public final String name;

    /** Selects whether work can be invoiced. */
    public final boolean isBillable;

    /** Project, Tasks, People, or none. */
    public final String billBy;

    /** Project, project_cost, task, task_fees, person, or none. */
    public final String budgetBy;

    /** Optional project code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String code;

    /** Optional project notes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** Construct the CreateProjectInput value. */
    @JsonCreator
    public CreateProjectInput(
            @JsonProperty("clientId") long clientId,
            @JsonProperty("name") String name,
            @JsonProperty("isBillable") boolean isBillable,
            @JsonProperty("billBy") String billBy,
            @JsonProperty("budgetBy") String budgetBy,
            @JsonProperty("code") String code,
            @JsonProperty("notes") String notes) {
        this.clientId = clientId;
        this.name = name == null ? "" : name;
        this.isBillable = isBillable;
        this.billBy = billBy == null ? "" : billBy;
        this.budgetBy = budgetBy == null ? "" : budgetBy;
        this.code = code == null ? "" : code;
        this.notes = notes == null ? "" : notes;
    }
}
