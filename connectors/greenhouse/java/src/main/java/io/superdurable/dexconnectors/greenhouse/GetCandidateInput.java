// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.annotation.*;

/** Identify one candidate visible to this connection. */
public final class GetCandidateInput {
    /** Positive Harvest candidate identifier. */
    public final long candidateId;

    /** Construct the GetCandidateInput for a Dex Flow. */
    @JsonCreator
    public GetCandidateInput(@JsonProperty("candidateId") long candidateId) {
        this.candidateId = candidateId;
    }
}
