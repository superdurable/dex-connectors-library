// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** GetCustomersByEmailInput identifies an exact non-secret customer email address. */
public final class GetCustomersByEmailInput {
    /** Email is the complete email address shown on the Customer.io People page. */
    public final String email;

    /** Construct the GetCustomersByEmailInput value. */
    @JsonCreator
    public GetCustomersByEmailInput(@JsonProperty("email") String email) {
        this.email = email == null ? "" : email;
    }
}
