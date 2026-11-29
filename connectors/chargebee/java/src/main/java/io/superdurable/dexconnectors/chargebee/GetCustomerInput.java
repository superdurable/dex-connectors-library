// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** GetCustomer request parameters. */
public final class GetCustomerInput {
    /** Site-specific customer identifier. */
    public final String customerId;

    /** Construct the get customer input. */
    @JsonCreator
    public GetCustomerInput(@JsonProperty("customerId") String customerId) {
        this.customerId = customerId == null ? "" : customerId;
    }
}
