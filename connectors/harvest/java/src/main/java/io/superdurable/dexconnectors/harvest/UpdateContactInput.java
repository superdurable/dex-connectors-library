// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest contact. */
public final class UpdateContactInput {
    /** ID is the positive contact ID. */
    public final long id;

    /** FirstName replaces the given name when supplied. */
    public final String firstName;

    /** LastName replaces the family name when supplied. */
    public final String lastName;

    /** Email replaces the email when supplied; blank clears it. */
    public final String email;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateContactInput(
            @JsonProperty("id") long id,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email) {
        this.id = id;
        this.firstName = firstName;
        this.lastName = lastName;
        this.email = email;
    }
}
