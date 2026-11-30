// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** LogCallInput supplies an external call to record on a lead. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class LogCallInput {
    /** LeadID identifies the existing lead. */
    public final String leadId;

    /** Direction is inbound or outbound. */
    public final String direction;

    /** DurationSeconds is the duration in seconds, from zero through 604800. */
    public final long durationSeconds;

    /** Phone is an optional E.164 number, such as +16505551234. */
    public final String phone;

    /** Note is optional plaintext context for the logged call. */
    public final String note;

    /** Construct the LogCallInput value. */
    @JsonCreator
    public LogCallInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("direction") String direction,
            @JsonProperty("durationSeconds") long durationSeconds,
            @JsonProperty("phone") String phone,
            @JsonProperty("note") String note) {
        this.leadId = leadId == null ? "" : leadId;
        this.direction = direction == null ? "" : direction;
        this.durationSeconds = durationSeconds;
        this.phone = phone;
        this.note = note;
    }
}
