// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** Absolute fields to set on a Harvest estimate. */
public final class UpdateEstimateInput {
    /** ID is the positive Harvest estimate ID. */
    public final long id;

    /** Number replaces the estimate number when supplied. */
    public final String number;

    /** Subject replaces the subject when supplied. */
    public final String subject;

    /** Notes replaces the notes when supplied; blank clears them. */
    public final String notes;

    /** Construct the update. Null fields retain their provider values. */
    @JsonCreator
    public UpdateEstimateInput(
            @JsonProperty("id") long id,
            @JsonProperty("number") String number,
            @JsonProperty("subject") String subject,
            @JsonProperty("notes") String notes) {
        this.id = id;
        this.number = number;
        this.subject = subject;
        this.notes = notes;
    }
}
