// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.chargebee;

import com.fasterxml.jackson.annotation.*;

/** Chargebee invoice status. */
public final class InvoiceStatus {
    /** Chargebee resource identifier. */
    public final String id;

    /** Status reported by the site. */
    public final String status;

    /** Billing currency code. */
    public final String currencyCode;

    /** Signed invoice total in the currency’s smallest unit. */
    public final long total;

    /** Construct the invoice status. */
    @JsonCreator
    public InvoiceStatus(
            @JsonProperty("id") String id,
            @JsonProperty("status") String status,
            @JsonProperty("currencyCode") String currencyCode,
            @JsonProperty("total") long total) {
        this.id = id == null ? "" : id;
        this.status = status == null ? "" : status;
        this.currencyCode = currencyCode == null ? "" : currencyCode;
        this.total = total;
    }
}
