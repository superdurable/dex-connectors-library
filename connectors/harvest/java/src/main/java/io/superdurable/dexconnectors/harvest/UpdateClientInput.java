// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest client. */
public final class UpdateClientInput {
    /** ID is the positive Harvest client ID. */
    public final long id;

    /** Name replaces the display name when supplied. */
    public final String name;

    /** IsActive sets the active or archived state when supplied. */
    public final Boolean isActive;

    /** Address replaces the address when supplied; empty clears it. */
    public final String address;

    /** Currency replaces the ISO 4217 currency when supplied. */
    public final String currency;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateClientInput(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("isActive") Boolean isActive,
            @JsonProperty("address") String address,
            @JsonProperty("currency") String currency) {
        this.id = id;
        this.name = name;
        this.isActive = isActive;
        this.address = address;
        this.currency = currency;
    }
}
