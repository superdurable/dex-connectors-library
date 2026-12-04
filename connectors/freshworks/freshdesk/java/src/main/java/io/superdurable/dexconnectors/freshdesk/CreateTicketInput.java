// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Creates one Freshdesk ticket for a requester. */
public final class CreateTicketInput {
    /** Required subject. */
    public final String subject;

    /** Required plain-text description. */
    public final String description;

    /** Requester identified by email. */
    public final TicketRequesterInput requester;

    /** Status, or zero for Freshdesk's default. */
    public final long status;

    /** Priority, or zero for Freshdesk's default. */
    public final long priority;

    /** Account-defined type. Empty selects no type. */
    public final String type;

    /** Initial tags. */
    public final List<String> tags;

    /** Group ID. Zero selects default routing. */
    public final long groupId;

    /** Agent ID, or zero for no initial assignment. */
    public final long responderId;

    /** Construct the CreateTicketInput value. */
    @JsonCreator
    public CreateTicketInput(
            @JsonProperty("subject") String subject,
            @JsonProperty("description") String description,
            @JsonProperty("requester") TicketRequesterInput requester,
            @JsonProperty("status") long status,
            @JsonProperty("priority") long priority,
            @JsonProperty("type") String type,
            @JsonProperty("tags") List<String> tags,
            @JsonProperty("groupId") long groupId,
            @JsonProperty("responderId") long responderId) {
        this.subject = subject == null ? "" : subject;
        this.description = description == null ? "" : description;
        this.requester = requester;
        this.status = status;
        this.priority = priority;
        this.type = type == null ? "" : type;
        this.tags =
                tags == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tags));
        this.groupId = groupId;
        this.responderId = responderId;
    }
}
