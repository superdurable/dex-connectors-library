// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** InvoicePage contains one invoice page and its next cursor. */
public final class InvoicePage {
    /** Invoices are the records in this page. */
    public final List<InvoiceRecord> invoices;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest InvoicePage value. */
    @JsonCreator
    public InvoicePage(
            @JsonProperty("invoices") List<InvoiceRecord> invoices,
            @JsonProperty("nextCursor") String nextCursor) {
        this.invoices = invoices == null ? Collections.emptyList() : invoices;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
