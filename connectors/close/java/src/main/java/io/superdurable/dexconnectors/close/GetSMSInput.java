// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetSMSInput identifies a Close SMS activity. */
public final class GetSMSInput {
    /** SMSID is the Close acti_ identifier. */
    public final String smsId;

    /** Construct the GetSMSInput value. */
    @JsonCreator
    public GetSMSInput(@JsonProperty("smsId") String smsId) {
        this.smsId = smsId == null ? "" : smsId;
    }
}
