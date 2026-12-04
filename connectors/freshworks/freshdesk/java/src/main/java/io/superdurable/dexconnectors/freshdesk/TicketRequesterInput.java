// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Identifies an existing or new requester by email. */
public final class TicketRequesterInput {
    /** Bare email address. */
    public final String email;

    /** Name used when Freshdesk creates the contact. Empty lets Freshdesk derive it. */
    public final String name;

    /** Construct the TicketRequesterInput value. */
    @JsonCreator
    public TicketRequesterInput(
            @JsonProperty("email") String email, @JsonProperty("name") String name) {
        this.email = email == null ? "" : email;
        this.name = name == null ? "" : name;
    }
}
