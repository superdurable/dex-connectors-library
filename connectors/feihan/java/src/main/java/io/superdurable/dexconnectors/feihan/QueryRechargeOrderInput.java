// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.feihan;

import com.fasterxml.jackson.annotation.*;

/** Select a Feihan recharge order. */
public final class QueryRechargeOrderInput {
    /** Merchant order identifier used to create the recharge. */
    public final String merchantOrderId;

    /** Select a Feihan recharge order. */
    @JsonCreator
    public QueryRechargeOrderInput(@JsonProperty("merchantOrderId") String merchantOrderId) {
        this.merchantOrderId = merchantOrderId == null ? "" : merchantOrderId;
    }
}
