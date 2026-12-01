// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.outlookmail;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A mailbox address and optional display name. */
public final class EmailAddress {
    /** Display name, when provided. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;
    /** SMTP address. */
    public final String address;

    /**
     * Construct the response value.
     *
     * @param name Display name, when provided.
     * @param address SMTP address.
     */
    @JsonCreator
    public EmailAddress(
            @JsonProperty("name") String name,
            @JsonProperty("address") String address) {
        this.name = name;
        this.address = address;
    }
}
