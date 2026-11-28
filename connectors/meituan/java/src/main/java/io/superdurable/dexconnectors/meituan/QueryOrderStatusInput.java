// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import com.fasterxml.jackson.annotation.*;

/** Select a delivery order for a status query. */
public final class QueryOrderStatusInput {
    /** Delivery activity ID used when creating the order. */
    public final long deliveryId;

    /** Order ID issued by Meituan Delivery. */
    public final String meituanOrderId;

    /** Select a delivery order for a status query. */
    @JsonCreator
    public QueryOrderStatusInput(
            @JsonProperty("deliveryId") long deliveryId,
            @JsonProperty("meituanOrderId") String meituanOrderId) {
        this.deliveryId = deliveryId;
        this.meituanOrderId = meituanOrderId == null ? "" : meituanOrderId;
    }
}
