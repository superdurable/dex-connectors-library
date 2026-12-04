// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** ListInvoices request parameters. */
public final class ListInvoicesInput {
    /** Requested page size, from 1 to 100. Zero uses the provider default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Opaque pagination token. Blank starts at the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String offset;

    /** Construct the list invoices input. */
    @JsonCreator
    public ListInvoicesInput(
            @JsonProperty("limit") long limit, @JsonProperty("offset") String offset) {
        this.limit = limit;
        this.offset = offset == null ? "" : offset;
    }
}
