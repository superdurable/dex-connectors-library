// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.close;

import com.fasterxml.jackson.annotation.*;

/** CreateTaskInput supplies fields for a new lead task. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public final class CreateTaskInput {
    /** LeadID identifies the existing lead. */
    public final String leadId;

    /** Text is a nonempty task description. */
    public final String text;

    /** AssignedTo optionally identifies a Close user; blank uses the connection user. */
    public final String assignedTo;

    /** Date optionally sets an ISO 8601 due date as YYYY-MM-DD; blank uses Close's default. */
    public final String date;

    /** Construct the CreateTaskInput value. */
    @JsonCreator
    public CreateTaskInput(
            @JsonProperty("leadId") String leadId,
            @JsonProperty("text") String text,
            @JsonProperty("assignedTo") String assignedTo,
            @JsonProperty("date") String date) {
        this.leadId = leadId == null ? "" : leadId;
        this.text = text == null ? "" : text;
        this.assignedTo = assignedTo;
        this.date = date;
    }
}
