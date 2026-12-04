// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ContactRecord is a Harvest client contact. */
public final class ContactRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** ClientID identifies the owning client. */
    public final long clientId;

    /** FirstName is the contact's given name. */
    public final String firstName;

    /** LastName is the contact's family name. */
    public final String lastName;

    /** Email is the optional contact email. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;

    /** Construct the Harvest ContactRecord value. */
    @JsonCreator
    public ContactRecord(
            @JsonProperty("id") long id,
            @JsonProperty("clientId") long clientId,
            @JsonProperty("firstName") String firstName,
            @JsonProperty("lastName") String lastName,
            @JsonProperty("email") String email) {
        this.id = id;
        this.clientId = clientId;
        this.firstName = firstName == null ? "" : firstName;
        this.lastName = lastName == null ? "" : lastName;
        this.email = email == null ? "" : email;
    }
}
