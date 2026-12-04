// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateClientInput {
    /** New client's nonempty display name. */
    public final String name;

    /** Omit the active state to use the Harvest default. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isActive;

    /** Optional physical or mailing address. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String address;

    /** Optional ISO 4217 currency code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String currency;

    /** Construct the CreateClientInput value. */
    @JsonCreator
    public CreateClientInput(
            @JsonProperty("name") String name,
            @JsonProperty("isActive") Boolean isActive,
            @JsonProperty("address") String address,
            @JsonProperty("currency") String currency) {
        this.name = name == null ? "" : name;
        this.isActive = isActive;
        this.address = address == null ? "" : address;
        this.currency = currency == null ? "" : currency;
    }
}
