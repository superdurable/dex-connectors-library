// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Changes one Freshdesk ticket's assignments, status, priority, or tags. */
public final class UpdateTicketInput {
    /** Positive Freshdesk ticket ID. */
    public final long ticketId;

    /** Freshdesk status, or zero to keep it. */
    public final long status;

    /** Priority from 1 through 4, or zero to keep it. */
    public final long priority;

    /** New group ID, or zero to keep it. */
    public final long groupId;

    /** New agent ID, or zero to keep it. */
    public final long responderId;

    /** Tags to add, preserving existing spelling. */
    public final List<String> addTags;

    /** Tags to remove, ignoring case. */
    public final List<String> removeTags;

    /** Construct the UpdateTicketInput value. */
    @JsonCreator
    public UpdateTicketInput(
            @JsonProperty("ticketId") long ticketId,
            @JsonProperty("status") long status,
            @JsonProperty("priority") long priority,
            @JsonProperty("groupId") long groupId,
            @JsonProperty("responderId") long responderId,
            @JsonProperty("addTags") List<String> addTags,
            @JsonProperty("removeTags") List<String> removeTags) {
        this.ticketId = ticketId;
        this.status = status;
        this.priority = priority;
        this.groupId = groupId;
        this.responderId = responderId;
        this.addTags =
                addTags == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(addTags));
        this.removeTags =
                removeTags == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(removeTags));
    }
}
