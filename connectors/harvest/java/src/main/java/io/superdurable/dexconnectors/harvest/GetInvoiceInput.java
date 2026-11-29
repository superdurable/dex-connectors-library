// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** GetInvoiceInput identifies an invoice by its Harvest ID. */
public final class GetInvoiceInput {
    /** Harvest id. */
    public final long id;

    /** Construct the Harvest GetInvoiceInput value. */
    @JsonCreator
    public GetInvoiceInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
