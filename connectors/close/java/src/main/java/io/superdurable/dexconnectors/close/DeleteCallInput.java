// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** DeleteCallInput identifies a call activity to remove. */
public final class DeleteCallInput {
    /** CallID identifies the call activity to remove. */
    public final String callId;

    /** Construct the DeleteCallInput value. */
    @JsonCreator
    public DeleteCallInput(@JsonProperty("callId") String callId) {
        this.callId = callId == null ? "" : callId;
    }
}
