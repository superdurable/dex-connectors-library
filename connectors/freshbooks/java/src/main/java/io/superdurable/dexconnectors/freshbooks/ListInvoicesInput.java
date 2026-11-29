// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.annotation.*;

/** Select one page of invoices in an accounting account. */
public final class ListInvoicesInput {
    /** Nonsecret accounting account identifier. */
    public final String accountId;

    /** One-based page up to 10000. Zero selects page one. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long page;

    /** Construct the ListInvoicesInput value used by Dex Steps. */
    @JsonCreator
    public ListInvoicesInput(
            @JsonProperty("accountId") String accountId, @JsonProperty("page") long page) {
        this.accountId = accountId;
        this.page = page;
    }
}
