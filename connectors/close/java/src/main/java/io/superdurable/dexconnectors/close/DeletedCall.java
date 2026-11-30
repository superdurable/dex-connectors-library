// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeletedCall confirms that a call activity is absent. */
public final class DeletedCall {
    /** CallID identifies the absent call. */
    public final String callId;

    /** Construct the DeletedCall value. */
    @JsonCreator
    public DeletedCall(@JsonProperty("callId") String callId) {
        this.callId = callId == null ? "" : callId;
    }
}
