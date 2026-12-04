// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** UpdateCallInput replaces selected call fields. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class UpdateCallInput {

    /** CallID identifies the call activity to change. */
    public final String callId;

    /** Note replaces the plaintext note when present. */
    public final String note;

    /** OutcomeID replaces the Close call outcome when present. */
    public final String outcomeId;

    /** Construct the UpdateCallInput value. */
    @JsonCreator
    public UpdateCallInput(
            @JsonProperty("callId") String callId,
            @JsonProperty("note") String note,
            @JsonProperty("outcomeId") String outcomeId) {
        this.callId = callId == null ? "" : callId;
        this.note = note;
        this.outcomeId = outcomeId;
    }
}
