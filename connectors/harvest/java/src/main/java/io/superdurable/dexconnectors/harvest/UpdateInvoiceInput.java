// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest invoice. */
public final class UpdateInvoiceInput {
    /** ID is the positive Harvest invoice ID. */
    public final long id;

    /** Number replaces the invoice number when supplied. */
    public final String number;

    /** Subject replaces the subject when supplied. */
    public final String subject;

    /** Notes replaces the notes when supplied; blank clears them. */
    public final String notes;

    /** DueDate replaces the due date as an ISO calendar date. */
    public final String dueDate;

    /** PaymentTerm replaces the payment term. */
    public final String paymentTerm;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateInvoiceInput(
            @JsonProperty("id") long id,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("notes") String notes,
            @JsonProperty("dueDate") String dueDate,
            @JsonProperty("paymentTerm") String paymentTerm) {
        this.id = id;
        this.number = number;
        this.subject = subject;
        this.notes = notes;
        this.dueDate = dueDate;
        this.paymentTerm = paymentTerm;
    }
}
