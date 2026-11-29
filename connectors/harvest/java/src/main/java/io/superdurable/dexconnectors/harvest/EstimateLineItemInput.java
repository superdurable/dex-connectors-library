// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class EstimateLineItemInput {
    /** Configured Harvest estimate item category. */
    public final String kind;

    /** Describes the quoted work. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String description;

    /** Positive item count or duration. */
    public final double quantity;

    /** Nonnegative amount in the estimate currency. */
    public final double unitPrice;

    /** Taxed applies the estimate's first tax percentage. */
    public final boolean taxed;

    /** Construct the EstimateLineItemInput value. */
    @JsonCreator
    public EstimateLineItemInput(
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
