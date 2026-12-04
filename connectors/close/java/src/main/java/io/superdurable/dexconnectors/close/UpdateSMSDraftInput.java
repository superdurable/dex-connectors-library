// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateSMSDraftInput replaces text on an existing draft without sending it. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateSMSDraftInput {

    /** SMSID identifies the draft. */
    public final String smsId;

    /** Text replaces the message content. */
    public final String text;

    /** Construct the UpdateSMSDraftInput value. */
    @JsonCreator
    public UpdateSMSDraftInput(
            @JsonProperty("smsId") String smsId, @JsonProperty("text") String text) {
        this.smsId = smsId == null ? "" : smsId;
        this.text = text == null ? "" : text;
    }
}
