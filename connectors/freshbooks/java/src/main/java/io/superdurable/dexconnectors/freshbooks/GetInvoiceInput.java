// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.annotation.*;

/** Select an invoice by its account and numeric ID. */
public final class GetInvoiceInput {
    /** Nonsecret accounting account identifier. */
    public final String accountId;

    /** Positive numeric invoice identifier. */
    public final long invoiceId;

    /** Construct the GetInvoiceInput value used by Dex Steps. */
    @JsonCreator
    public GetInvoiceInput(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("invoiceId") long invoiceId) {
        this.accountId = accountId;
        this.invoiceId = invoiceId;
    }
}
