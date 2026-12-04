// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateEmailDraftInput replaces content on an existing draft without sending it. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateEmailDraftInput {

    /** EmailID identifies the draft. */
    public final String emailId;

    /** Subject replaces the subject when present. */
    public final String subject;

    /** BodyText replaces the plaintext content when present. */
    public final String bodyText;

    /** Construct the UpdateEmailDraftInput value. */
    @JsonCreator
    public UpdateEmailDraftInput(
            @JsonProperty("emailId") String emailId,
            @JsonProperty("subject") String subject,
            @JsonProperty("bodyText") String bodyText) {
        this.emailId = emailId == null ? "" : emailId;
        this.subject = subject;
        this.bodyText = bodyText;
    }
}
