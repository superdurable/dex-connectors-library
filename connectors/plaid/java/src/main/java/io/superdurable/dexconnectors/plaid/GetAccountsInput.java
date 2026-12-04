// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Read the linked accounts of a specific Item. */
public final class GetAccountsInput {
    /** Non-secret linked Item ID. */
    public final String itemId;

    /**
     * Restore the declared fields from a Dex payload.
     *
     * @param itemId Non-secret linked Item ID.
     */
    @JsonCreator
    public GetAccountsInput(@JsonProperty("itemId") String itemId) {
        this.itemId = itemId;
    }
}
