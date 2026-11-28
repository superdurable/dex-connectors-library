// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.meituan;

import com.fasterxml.jackson.annotation.*;

/** Order identifiers and current delivery status without rider information. */
public final class OrderStatusResult {
    /** Delivery activity ID used when creating the order. */
    public final long deliveryId;

    /** Order ID issued by Meituan Delivery. */
    public final String meituanOrderId;

    /** Merchant order ID confirmed by the provider. */
    public final String merchantOrderId;

    /** Delivery state code returned by Meituan. */
    public final long status;

    /** Unix timestamp of the most recent status change, in seconds. */
    public final long operatedAt;

    /** Order identifiers and current delivery status without rider information. */
    @JsonCreator
    public OrderStatusResult(
            @JsonProperty("deliveryId") long deliveryId,
            @JsonProperty("meituanOrderId") String meituanOrderId,
            @JsonProperty("merchantOrderId") String merchantOrderId,
            @JsonProperty("status") long status,
            @JsonProperty("operatedAt") long operatedAt) {
        this.deliveryId = deliveryId;
        this.meituanOrderId = meituanOrderId == null ? "" : meituanOrderId;
        this.merchantOrderId = merchantOrderId == null ? "" : merchantOrderId;
        this.status = status;
        this.operatedAt = operatedAt;
    }
}
