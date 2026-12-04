// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteEmailInput identifies an email activity to remove. */
public final class DeleteEmailInput {
    /** EmailID identifies the activity. */
    public final String emailId;

    /** Construct the DeleteEmailInput value. */
    @JsonCreator
    public DeleteEmailInput(@JsonProperty("emailId") String emailId) {
        this.emailId = emailId == null ? "" : emailId;
    }
}
