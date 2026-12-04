// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateInvoiceInput {
    /** Identifies the billed client. */
    public final long clientId;

    /** Sets the invoice number; blank lets Harvest assign one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String number;

    /** Invoice subject. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String subject;

    /** Notes appear on the invoice. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** ISO calendar date. Leave blank to use the payment term. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String dueDate;

    /** One of Harvest's supported terms; blank uses its default. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String paymentTerm;

    /** Items to bill. */
    public final java.util.List<InvoiceLineItemInput> lineItems;

    /** Construct the CreateInvoiceInput value. */
    @JsonCreator
    public CreateInvoiceInput(
            @JsonProperty("clientId") long clientId,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("notes") String notes,
            @JsonProperty("dueDate") String dueDate,
            @JsonProperty("paymentTerm") String paymentTerm,
            @JsonProperty("lineItems") java.util.List<InvoiceLineItemInput> lineItems) {
        this.clientId = clientId;
        this.number = number == null ? "" : number;
        this.subject = subject == null ? "" : subject;
        this.notes = notes == null ? "" : notes;
        this.dueDate = dueDate == null ? "" : dueDate;
        this.paymentTerm = paymentTerm == null ? "" : paymentTerm;
        this.lineItems = lineItems;
    }
}
