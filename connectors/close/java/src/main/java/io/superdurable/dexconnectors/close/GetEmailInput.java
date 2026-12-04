// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetEmailInput identifies a Close email activity. */
public final class GetEmailInput {
    /** EmailID is the Close acti_ identifier. */
    public final String emailId;

    /** Construct the GetEmailInput value. */
    @JsonCreator
    public GetEmailInput(@JsonProperty("emailId") String emailId) {
        this.emailId = emailId == null ? "" : emailId;
    }
}
