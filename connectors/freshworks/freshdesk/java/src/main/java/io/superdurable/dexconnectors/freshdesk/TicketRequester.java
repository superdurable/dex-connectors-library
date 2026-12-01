// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Contact requesting support on a ticket. */
public final class TicketRequester {
    /** Freshdesk contact ID. */
    public final long id;

    /** Contact name. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;

    /** Primary email if supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String email;

    /** Construct the TicketRequester value. */
    @JsonCreator
    public TicketRequester(
            @JsonProperty("id") long id,
            @JsonProperty("name") String name,
            @JsonProperty("email") String email) {
        this.id = id;
        this.name = name;
        this.email = email;
    }
}
