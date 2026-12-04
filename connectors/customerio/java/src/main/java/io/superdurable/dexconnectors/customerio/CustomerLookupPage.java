// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.customerio;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** CustomerLookupPage contains Customer.io profile IDs matching an email. */
public final class CustomerLookupPage {
    /** Email is the address supplied to Customer.io. */
    public final String email;

    /** CustomerIDs are the matching cio_id values in provider order. */
    public final List<String> customerIDs;

    /** Construct the CustomerLookupPage value. */
    @JsonCreator
    public CustomerLookupPage(
            @JsonProperty("email") String email,
            @JsonProperty("customerIDs") List<String> customerIDs) {
        this.email = email == null ? "" : email;
        this.customerIDs = customerIDs == null ? Collections.emptyList() : customerIDs;
    }
}
