// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CallActivity identifies a recorded Close call and its result. */
public final class CallActivity {
    /** ID is the provider-assigned activity identifier. */
    public final String id;

    /** LeadID identifies the parent lead. */
    public final String leadId;

    /** Direction is inbound or outbound. */
    public final String direction;

    /** Status is the provider's call state. */
    public final String status;

    /** DurationSeconds is the optional call duration in seconds. */
    public final Long durationSeconds;

    /** Note is the plaintext call note. */
    public final String note;

    /** Construct the CallActivity value. */
    @JsonCreator
    public CallActivity(
            @JsonProperty("id") String id,
            @JsonProperty("leadId") String leadId,
            @JsonProperty("direction") String direction,
            @JsonProperty("status") String status,
            @JsonProperty("durationSeconds") Long durationSeconds,
            @JsonProperty("note") String note) {
        this.id = id == null ? "" : id;
        this.leadId = leadId == null ? "" : leadId;
        this.direction = direction == null ? "" : direction;
        this.status = status == null ? "" : status;
        this.durationSeconds = durationSeconds;
        this.note = note == null ? "" : note;
    }
}
