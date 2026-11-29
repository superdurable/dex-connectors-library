// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** Chargebee customer identity. */
public final class CustomerIdentity {
    /** Chargebee resource identifier. */
    public final String id;

    /** Customer email, omitted when unavailable. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;

    /** Construct the customer identity. */
    @JsonCreator
    public CustomerIdentity(@JsonProperty("id") String id, @JsonProperty("email") String email) {
        this.id = id == null ? "" : id;
        this.email = email == null ? "" : email;
    }
}
