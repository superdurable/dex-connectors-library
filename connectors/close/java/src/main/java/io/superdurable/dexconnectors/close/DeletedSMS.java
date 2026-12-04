// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedSMS confirms that an SMS activity is absent. */
public final class DeletedSMS {
    /** SMSID identifies the absent SMS. */
    public final String smsId;

    /** Construct the DeletedSMS value. */
    @JsonCreator
    public DeletedSMS(@JsonProperty("smsId") String smsId) {
        this.smsId = smsId == null ? "" : smsId;
    }
}
