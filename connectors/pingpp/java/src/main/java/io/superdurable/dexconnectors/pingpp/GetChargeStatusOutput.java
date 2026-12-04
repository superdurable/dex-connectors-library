// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingpp;

import com.fasterxml.jackson.annotation.*;

/** Read the payment status of a single charge. */
public final class GetChargeStatusOutput {
    /** Identifier of the requested charge. */
    public final String chargeId;

    /** Whether the charge has been paid. */
    public final boolean paid;

    /** Whether the charge has been refunded. */
    public final boolean refunded;

    /** Whether the charge has been reversed. */
    public final boolean reversed;

    /** Whether this is a live charge. */
    public final boolean liveMode;

    /** Construct the GetChargeStatusOutput wire value. */
    @JsonCreator
    public GetChargeStatusOutput(
            @JsonProperty("chargeId") String chargeId,
            @JsonProperty("paid") boolean paid,
            @JsonProperty("refunded") boolean refunded,
            @JsonProperty("reversed") boolean reversed,
            @JsonProperty("liveMode") boolean liveMode) {
        this.chargeId = chargeId == null ? "" : chargeId;
        this.paid = paid;
        this.refunded = refunded;
        this.reversed = reversed;
        this.liveMode = liveMode;
    }
}
