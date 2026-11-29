// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateUserInput {
    /** Invited user's first name. */
    public final String firstName;

    /** Invited user's last name. */
    public final String lastName;

    /** Invited user's email address. */
    public final String email;

    /** Marks the teammate as a contractor. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isContractor;

    /** Construct the CreateUserInput value. */
    @JsonCreator
    public CreateUserInput(
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email,
            @JsonProperty("isContractor") Boolean isContractor) {
        this.firstName = firstName == null ? "" : firstName;
        this.lastName = lastName == null ? "" : lastName;
        this.email = email == null ? "" : email;
        this.isContractor = isContractor;
    }
}
