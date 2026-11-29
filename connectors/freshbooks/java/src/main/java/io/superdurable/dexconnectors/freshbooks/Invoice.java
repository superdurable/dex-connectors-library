// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshbooks;

import com.fasterxml.jackson.annotation.*;

/** Selected public fields of an invoice. */
public final class Invoice {
    /** Owning accounting account. */
    public final String accountId;

    /** Stable invoice identifier. */
    public final long invoiceId;

    /** Displayed document number including leading zeroes. */
    public final String invoiceNumber;

    /** Exact decimal total supplied by FreshBooks. */
    public final String amount;

    /** Three-letter uppercase currency code. */
    public final String currencyCode;

    /** Payment status supplied by FreshBooks. */
    public final String paymentStatus;

    /** Construct the Invoice value used by Dex Steps. */
    @JsonCreator
    public Invoice(
            @JsonProperty("accountId") String accountId,
            @JsonProperty("invoiceId") long invoiceId,
            @JsonProperty("invoiceNumber") String invoiceNumber,
            @JsonProperty("amount") String amount,
            @JsonProperty("currencyCode") String currencyCode,
            @JsonProperty("paymentStatus") String paymentStatus) {
        this.accountId = accountId;
        this.invoiceId = invoiceId;
        this.invoiceNumber = invoiceNumber;
        this.amount = amount;
        this.currencyCode = currencyCode;
        this.paymentStatus = paymentStatus;
    }
}
