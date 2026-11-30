// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteContactInput identifies one contact to remove. */
public final class DeleteContactInput {
    /** ContactID is the Close cont_ identifier. */
    public final String contactId;

    /** Construct the DeleteContactInput value. */
    @JsonCreator
    public DeleteContactInput(@JsonProperty("contactId") String contactId) {
        this.contactId = contactId == null ? "" : contactId;
    }
}
