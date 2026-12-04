// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ClientRecord is the public identity and editable details of a Harvest client. */
public final class ClientRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** Name is the client display name. */
    public final String name;

    /** IsActive reports whether the client is active rather than archived. */
    public final boolean isActive;

    /** Address is the optional physical or mailing address. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String address;

    /** Currency is the client's ISO currency code. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String currency;

    /** Construct the Harvest ClientRecord value. */
    @JsonCreator
    public ClientRecord(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("isActive") boolean isActive,
            @JsonProperty("address") String address,
            @JsonProperty("currency") String currency) {
        this.id = id;
        this.name = name == null ? "" : name;
        this.isActive = isActive;
        this.address = address == null ? "" : address;
        this.currency = currency == null ? "" : currency;
    }
}
