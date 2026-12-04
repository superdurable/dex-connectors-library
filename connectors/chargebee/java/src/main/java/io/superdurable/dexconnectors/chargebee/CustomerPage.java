// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

import java.util.List;

/** One page of customer metadata. */
public final class CustomerPage {
    /** Returned customer metadata in provider order. */
    public final List<CustomerIdentity> customers;

    /** Token for the next page, omitted on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextOffset;

    /** Construct the customer page. */
    @JsonCreator
    public CustomerPage(
            @JsonProperty("customers") List<CustomerIdentity> customers,
            @JsonProperty("nextOffset") String nextOffset) {
        this.customers =
                java.util.Collections.unmodifiableList(new java.util.ArrayList<>(customers));
        this.nextOffset = nextOffset == null ? "" : nextOffset;
    }
}
