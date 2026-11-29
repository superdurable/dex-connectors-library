// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest expense. */
public final class UpdateExpenseInput {
    /** ID is the positive Harvest expense ID. */
    public final long id;

    /** SpentDate replaces the occurrence date in ISO form. */
    public final String spentDate;

    /** TotalCost replaces the positive cost in client currency. */
    public final Double totalCost;

    /** Notes replaces the description; blank clears it. */
    public final String notes;

    /** Billable replaces whether the expense is billed. */
    public final Boolean billable;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateExpenseInput(
            @JsonProperty("id") long id,
            @JsonProperty("spentDate") String spentDate,
            @JsonProperty("totalCost") Double totalCost,
            @JsonProperty("notes") String notes,
            @JsonProperty("billable") Boolean billable) {
        this.id = id;
        this.spentDate = spentDate;
        this.totalCost = totalCost;
        this.notes = notes;
        this.billable = billable;
    }
}
