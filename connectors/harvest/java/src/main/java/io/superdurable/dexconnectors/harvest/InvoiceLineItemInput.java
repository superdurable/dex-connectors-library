// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class InvoiceLineItemInput {
    /** Configured Harvest invoice item category. */
    public final String kind;

    /** Describes the billed work or item. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** Positive item count or duration. */
    public final double quantity;

    /** Nonnegative amount in the invoice currency. */
    public final double unitPrice;

    /** Taxed applies the invoice's first tax percentage. */
    public final boolean taxed;

    /** Construct the InvoiceLineItemInput value. */
    @JsonCreator
    public InvoiceLineItemInput(
            @JsonProperty("kind") String kind,
            @JsonProperty("description") String description,
            @JsonProperty("quantity") double quantity,
            @JsonProperty("unitPrice") double unitPrice,
            @JsonProperty("taxed") boolean taxed) {
        this.kind = kind == null ? "" : kind;
        this.description = description == null ? "" : description;
        this.quantity = quantity;
        this.unitPrice = unitPrice;
        this.taxed = taxed;
    }
}
