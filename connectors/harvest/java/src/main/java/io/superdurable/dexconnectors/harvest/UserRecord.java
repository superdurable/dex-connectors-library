// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** UserRecord is a Harvest teammate's identity and active state. */
public final class UserRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** FirstName is the user's first name. */
    public final String firstName;

    /** LastName is the user's last name. */
    public final String lastName;

    /** Email is the user's account email address. */
    public final String email;

    /** IsActive reports whether the user is active. */
    public final boolean isActive;

    /** Construct the Harvest UserRecord value. */
    @JsonCreator
    public UserRecord(
            @JsonProperty("id") long id,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email,
            @JsonProperty("isActive") boolean isActive) {
        this.id = id;
        this.firstName = firstName == null ? "" : firstName;
        this.lastName = lastName == null ? "" : lastName;
        this.email = email == null ? "" : email;
        this.isActive = isActive;
    }
}
