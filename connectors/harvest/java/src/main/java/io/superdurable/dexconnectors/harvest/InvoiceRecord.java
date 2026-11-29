// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** InvoiceRecord contains summary fields for a Harvest invoice. */
public final class InvoiceRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** ClientID identifies the billed client. */
    public final long clientId;

    /** Number is the invoice number. */
    public final String number;

    /** Subject is the invoice subject. */
    public final String subject;

    /** State is draft, open, paid, or closed. */
    public final String state;

    /** Amount is the invoice total in its currency. */
    public final double amount;

    /** DueAmount is the unpaid amount in its currency. */
    public final double dueAmount;

    /** IssueDate is the issue date in YYYY-MM-DD form. */
    public final String issueDate;

    /** DueDate is the due date in YYYY-MM-DD form. */
    public final String dueDate;

    /** Construct the Harvest InvoiceRecord value. */
    @JsonCreator
    public InvoiceRecord(
            @JsonProperty("id") long id,
            @JsonProperty("clientId") long clientId,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("state") String state,
            @JsonProperty("amount") double amount,
            @JsonProperty("dueAmount") double dueAmount,
            @JsonProperty("issueDate") String issueDate,
            @JsonProperty("dueDate") String dueDate) {
        this.id = id;
        this.clientId = clientId;
        this.number = number == null ? "" : number;
        this.subject = subject == null ? "" : subject;
        this.state = state == null ? "" : state;
        this.amount = amount;
        this.dueAmount = dueAmount;
        this.issueDate = issueDate == null ? "" : issueDate;
        this.dueDate = dueDate == null ? "" : dueDate;
    }
}
