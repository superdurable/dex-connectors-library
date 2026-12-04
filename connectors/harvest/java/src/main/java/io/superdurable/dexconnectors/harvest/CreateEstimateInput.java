// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Fields for the Harvest creation request. */
public final class CreateEstimateInput {
    /** Identifies the quoted client. */
    public final long clientId;

    /** Sets the estimate number; blank lets Harvest assign one. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String number;

    /** Estimate subject. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String subject;

    /** Notes appear on the estimate. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String notes;

    /** Quoted items. */
    public final java.util.List<EstimateLineItemInput> lineItems;

    /** Construct the CreateEstimateInput value. */
    @JsonCreator
    public CreateEstimateInput(
            @JsonProperty("clientId") long clientId,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("notes") String notes,
            @JsonProperty("lineItems") java.util.List<EstimateLineItemInput> lineItems) {
        this.clientId = clientId;
        this.number = number == null ? "" : number;
        this.subject = subject == null ? "" : subject;
        this.notes = notes == null ? "" : notes;
        this.lineItems = lineItems;
    }
}
