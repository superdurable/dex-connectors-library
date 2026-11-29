// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** GetInvoice request parameters. */
public final class GetInvoiceInput {
    /** Site-specific invoice identifier. */
    public final String invoiceId;

    /** Construct the get invoice input. */
    @JsonCreator
    public GetInvoiceInput(@JsonProperty("invoiceId") String invoiceId) {
        this.invoiceId = invoiceId == null ? "" : invoiceId;
    }
}
