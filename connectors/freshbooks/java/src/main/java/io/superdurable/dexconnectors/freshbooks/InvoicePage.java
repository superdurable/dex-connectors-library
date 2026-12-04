// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of FreshBooks invoices without client contact details. */
public final class InvoicePage {
    /** Owning accounting account. */
    public final String accountId;

    /** Invoices in provider order. */
    public final List<Invoice> invoices;

    /** Current one-based page. */
    public final long page;

    /** Number of pages in the account. */
    public final long pageCount;

    /** Total invoices across all pages. */
    public final long total;

    /** Construct the InvoicePage value used by Dex Steps. */
    @JsonCreator
    public InvoicePage(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("invoices") List<Invoice> invoices,
            @JsonProperty("page") long page,
            @JsonProperty("pageCount") long pageCount,
            @JsonProperty("total") long total) {
        this.accountId = accountId;
        this.invoices = invoices;
        this.page = page;
        this.pageCount = pageCount;
        this.total = total;
    }
}
