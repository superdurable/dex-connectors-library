// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ExpenseRecord summarizes a Harvest expense. */
public final class ExpenseRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** ProjectID identifies the charged project. */
    public final long projectId;

    /** CategoryID identifies the expense category. */
    public final long categoryId;

    /** Notes describe the expense. */
    public final String notes;

    /** TotalCost is the cost in the client's currency. */
    public final double totalCost;

    /** SpentDate is the date the expense occurred. */
    public final String spentDate;

    /** Billable reports whether the expense is billable. */
    public final boolean billable;

    /** Construct the Harvest ExpenseRecord value. */
    @JsonCreator
    public ExpenseRecord(
            @JsonProperty("id") long id,
            @JsonProperty("projectId") long projectId,
            @JsonProperty("categoryId") long categoryId,
            @JsonProperty("notes") String notes,
            @JsonProperty("totalCost") double totalCost,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("billable") boolean billable) {
        this.id = id;
        this.projectId = projectId;
        this.categoryId = categoryId;
        this.notes = notes == null ? "" : notes;
        this.totalCost = totalCost;
        this.spentDate = spentDate == null ? "" : spentDate;
        this.billable = billable;
    }
}
