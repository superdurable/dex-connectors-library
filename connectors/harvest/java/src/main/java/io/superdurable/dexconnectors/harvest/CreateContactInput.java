// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateContactInput {
    /** Positive owner client ID. */
    public final long clientId;

    /** Contact's given name. */
    public final String firstName;

    /** Contact's family name. */
    public final String lastName;

    /** Optional email address. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;

    /** Construct the CreateContactInput value. */
    @JsonCreator
    public CreateContactInput(
            @JsonProperty("clientId") long clientId,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email) {
        this.clientId = clientId;
        this.firstName = firstName == null ? "" : firstName;
        this.lastName = lastName == null ? "" : lastName;
        this.email = email == null ? "" : email;
    }
}
