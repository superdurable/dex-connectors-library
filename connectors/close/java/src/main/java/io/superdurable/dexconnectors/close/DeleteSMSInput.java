// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteSMSInput identifies an SMS activity to remove. */
public final class DeleteSMSInput {
    /** SMSID identifies the activity. */
    public final String smsId;

    /** Construct the DeleteSMSInput value. */
    @JsonCreator
    public DeleteSMSInput(@JsonProperty("smsId") String smsId) {
        this.smsId = smsId == null ? "" : smsId;
    }
}
