// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetContactInput identifies one Close contact. */
public final class GetContactInput {
    /** ContactID is the Close cont_ identifier. */
    public final String contactId;

    /** Construct the GetContactInput value. */
    @JsonCreator
    public GetContactInput(@JsonProperty("contactId") String contactId) {
        this.contactId = contactId == null ? "" : contactId;
    }
}
