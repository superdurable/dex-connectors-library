// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Accounts returned for the requested Item. */
public final class AccountsSnapshot {
    /** Linked Item ID. */
    public final String itemId;

    /** Account summaries in provider order. */
    public final List<AccountSummary> accounts;

    /**
     * Restore the declared fields from a Dex payload.
     *
     * @param itemId Linked Item ID.
     * @param accounts Account summaries in provider order.
     */
    @JsonCreator
    public AccountsSnapshot(
            @JsonProperty("itemId") String itemId,
            @JsonProperty("accounts") List<AccountSummary> accounts) {
        this.itemId = itemId;
        this.accounts = accounts;
    }
}
