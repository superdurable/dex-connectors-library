// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.esign;

import com.fasterxml.jackson.annotation.*;

/** Existing signing flow to inspect. */
public final class GetSignFlowStatusInput {
    /** eSign signing flow identifier. */
    public final String signFlowId;

    /** Restore the signing flow identifier from Dex. */
    @JsonCreator
    public GetSignFlowStatusInput(@JsonProperty("signFlowId") String signFlowId) {
        this.signFlowId = signFlowId;
    }
}
