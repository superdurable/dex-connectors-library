// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Adds one private note or public reply to a Freshdesk ticket. */
public final class AddNoteInput {
    /** Positive Freshdesk ticket ID. */
    public final long ticketId;

    /** Required plain text, escaped before sending. */
    public final String body;

    /** Whether to email a public reply. False adds a private note. */
    public final boolean isPublicReply;

    /** Construct the AddNoteInput value. */
    @JsonCreator
    public AddNoteInput(
            @JsonProperty("ticketId") long ticketId,
            @JsonProperty("body") String body,
            @JsonProperty("isPublicReply") boolean isPublicReply) {
        this.ticketId = ticketId;
        this.body = body == null ? "" : body;
        this.isPublicReply = isPublicReply;
    }
}
