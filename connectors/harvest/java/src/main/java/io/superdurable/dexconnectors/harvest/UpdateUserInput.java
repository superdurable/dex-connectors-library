// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest user. */
public final class UpdateUserInput {
    /** ID is the positive Harvest user ID. */
    public final long id;

    /** FirstName replaces the first name when supplied. */
    public final String firstName;

    /** LastName replaces the last name when supplied. */
    public final String lastName;

    /** IsActive archives or restores the user when supplied. */
    public final Boolean isActive;

    /** IsContractor sets contractor status when supplied. */
    public final Boolean isContractor;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateUserInput(
            @JsonProperty("id") long id,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("isActive") Boolean isActive,
            @JsonProperty("isContractor") Boolean isContractor) {
        this.id = id;
        this.firstName = firstName;
        this.lastName = lastName;
        this.isActive = isActive;
        this.isContractor = isContractor;
    }
}
