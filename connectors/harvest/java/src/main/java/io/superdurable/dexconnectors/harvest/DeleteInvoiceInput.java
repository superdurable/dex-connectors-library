// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Resource identifier for a Harvest deletion. */
public final class DeleteInvoiceInput {
    /** Positive Harvest resource identifier. */
    public final long id;

    /** Construct the Harvest DeleteInvoiceInput value. */
    @JsonCreator
    public DeleteInvoiceInput(@JsonProperty("id") long id) {
        this.id = id;
    }
}
