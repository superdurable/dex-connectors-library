// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedEmail confirms that an email activity is absent. */
public final class DeletedEmail {
    /** EmailID identifies the absent email. */
    public final String emailId;

    /** Construct the DeletedEmail value. */
    @JsonCreator
    public DeletedEmail(@JsonProperty("emailId") String emailId) {
        this.emailId = emailId == null ? "" : emailId;
    }
}
