// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** SendSMSDraftInput identifies an existing SMS draft to send. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class SendSMSDraftInput {
    /** SMSID is the Close acti_ identifier of a draft SMS. */
    public final String smsId;

    /** Construct the SendSMSDraftInput value. */
    @JsonCreator
    public SendSMSDraftInput(@JsonProperty("smsId") String smsId) {
        this.smsId = smsId == null ? "" : smsId;
    }
}
