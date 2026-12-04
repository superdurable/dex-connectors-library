// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import com.fasterxml.jackson.annotation.*;

/** Input to the getChargeStatus query. */
public final class GetChargeStatusInput {
    /** Charge identifier beginning with ch_. */
    public final String chargeId;

    /** Construct the GetChargeStatusInput wire value. */
    @JsonCreator
    public GetChargeStatusInput(@JsonProperty("chargeId") String chargeId) {
        this.chargeId = chargeId == null ? "" : chargeId;
    }
}
