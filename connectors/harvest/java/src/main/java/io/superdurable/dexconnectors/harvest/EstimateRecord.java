// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** EstimateRecord contains summary fields for a Harvest estimate. */
public final class EstimateRecord {
    /** ID is assigned by Harvest. */
    public final long id;

    /** ClientID identifies the quoted client. */
    public final long clientId;

    /** Number is the estimate number. */
    public final String number;

    /** Subject is the estimate subject. */
    public final String subject;

    /** State is draft, sent, accepted, or declined. */
    public final String state;

    /** Amount is the estimate total in its currency. */
    public final double amount;

    /** IssueDate is the issue date in YYYY-MM-DD form. */
    public final String issueDate;

    /** Construct the Harvest EstimateRecord value. */
    @JsonCreator
    public EstimateRecord(
            @JsonProperty("id") long id,
            @JsonProperty("clientId") long clientId,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("state") String state,
            @JsonProperty("amount") double amount,
            @JsonProperty("issueDate") String issueDate) {
        this.id = id;
        this.clientId = clientId;
        this.number = number == null ? "" : number;
        this.subject = subject == null ? "" : subject;
        this.state = state == null ? "" : state;
        this.amount = amount;
        this.issueDate = issueDate == null ? "" : issueDate;
    }
}
