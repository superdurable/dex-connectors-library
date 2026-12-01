// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Conversation Freshdesk added to a ticket. */
public final class AddNoteOutput {
    /** Added note or reply. */
    public final TicketConversation conversation;

    /** Construct the AddNoteOutput value. */
    @JsonCreator
    public AddNoteOutput(@JsonProperty("conversation") TicketConversation conversation) {
        this.conversation = conversation;
    }
}
