// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** SendEmailDraftInput identifies an existing email draft to send. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class SendEmailDraftInput {
    /** EmailID is the Close acti_ identifier of a draft email. */
    public final String emailId;

    /** Construct the SendEmailDraftInput value. */
    @JsonCreator
    public SendEmailDraftInput(@JsonProperty("emailId") String emailId) {
        this.emailId = emailId == null ? "" : emailId;
    }
}
