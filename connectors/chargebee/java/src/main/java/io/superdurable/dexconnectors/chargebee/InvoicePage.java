// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of invoice metadata. */
public final class InvoicePage {
    /** Returned invoice metadata in provider order. */
    public final List<InvoiceStatus> invoices;

    /** Token for the next page, omitted on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextOffset;

    /** Construct the invoice page. */
    @JsonCreator
    public InvoicePage(
            @JsonProperty("invoices") List<InvoiceStatus> invoices,
            @JsonProperty("nextOffset") String nextOffset) {
        this.invoices = java.util.Collections.unmodifiableList(new java.util.ArrayList<>(invoices));
        this.nextOffset = nextOffset == null ? "" : nextOffset;
    }
}
