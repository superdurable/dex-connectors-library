// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.annotation.*;

/** Signing flow identifier and numeric status. */
public final class GetSignFlowStatusOutput {
    /** Identifier of the requested signing flow. */
    public final String signFlowId;

    /** Nonnegative signing status returned by eSign. */
    public final long signFlowStatus;

    /** Restore the signing status from Dex. */
    @JsonCreator
    public GetSignFlowStatusOutput(
            @JsonProperty("signFlowId") String signFlowId,
            @JsonProperty("signFlowStatus") long signFlowStatus) {
        this.signFlowId = signFlowId;
        this.signFlowStatus = signFlowStatus;
    }
}
