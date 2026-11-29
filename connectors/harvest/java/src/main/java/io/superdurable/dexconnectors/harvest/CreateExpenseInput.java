// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateExpenseInput {
    /** Identifies the project charged. */
    public final long projectId;

    /** Identifies the expense category. */
    public final long categoryId;

    /** ISO date when the expense occurred. */
    public final String spentDate;

    /** Positive amount in the client's currency. */
    public final double totalCost;

    /** Notes describe the expense. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** Sets whether the expense is billed to the client. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean billable;

    /** Construct the CreateExpenseInput value. */
    @JsonCreator
    public CreateExpenseInput(
            @JsonProperty("projectId") long projectId,
            @JsonProperty("categoryId") long categoryId,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("totalCost") double totalCost,
            @JsonProperty("notes") String notes,
            @JsonProperty("billable") Boolean billable) {
        this.projectId = projectId;
        this.categoryId = categoryId;
        this.spentDate = spentDate == null ? "" : spentDate;
        this.totalCost = totalCost;
        this.notes = notes == null ? "" : notes;
        this.billable = billable;
    }
}
