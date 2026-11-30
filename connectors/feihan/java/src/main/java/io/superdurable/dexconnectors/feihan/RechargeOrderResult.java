// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import com.fasterxml.jackson.annotation.*;

/** Recharge status returned by Feihan. */
public final class RechargeOrderResult {
    /** Order identifier confirmed by Feihan. */
    public final String merchantOrderId;

    /** Zero for processing, one for successful, or nine for failed. */
    public final long rechargeStatus;

    /** Recharge status returned by Feihan. */
    @JsonCreator
    public RechargeOrderResult(
            @JsonProperty("merchantOrderId") String merchantOrderId,
            @JsonProperty("rechargeStatus") long rechargeStatus) {
        this.merchantOrderId = merchantOrderId == null ? "" : merchantOrderId;
        this.rechargeStatus = rechargeStatus;
    }
}
