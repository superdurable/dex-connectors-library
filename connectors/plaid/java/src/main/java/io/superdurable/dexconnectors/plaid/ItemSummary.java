// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.plaid;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identity and enabled products for the bound Item. */
public final class ItemSummary {
    /** Linked Item ID. */
    public final String itemId;

    /** Institution identifier, omitted when unavailable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String institutionId;

    /** Enabled products in provider order. */
    public final List<String> products;

    /**
     * Restore the declared fields from a Dex payload.
     *
     * @param itemId Linked Item ID.
     * @param institutionId Institution identifier, omitted when unavailable.
     * @param products Enabled products in provider order.
     */
    @JsonCreator
    public ItemSummary(
            @JsonProperty("itemId") String itemId,
            @JsonProperty("institutionId") String institutionId,
            @JsonProperty("products") List<String> products) {
        this.itemId = itemId;
        this.institutionId = institutionId;
        this.products = products;
    }
}
