// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** GetCallInput identifies a single Close call activity. */
public final class GetCallInput {
    /** CallID is the Close acti_ identifier. */
    public final String callId;

    /** Construct the GetCallInput value. */
    @JsonCreator
    public GetCallInput(@JsonProperty("callId") String callId) {
        this.callId = callId == null ? "" : callId;
    }
}
