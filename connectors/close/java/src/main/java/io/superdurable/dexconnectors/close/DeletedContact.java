// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedContact confirms that a contact is absent. */
public final class DeletedContact {
    /** ContactID identifies the absent contact. */
    public final String contactId;

    /** Construct the DeletedContact value. */
    @JsonCreator
    public DeletedContact(@JsonProperty("contactId") String contactId) {
        this.contactId = contactId == null ? "" : contactId;
    }
}
