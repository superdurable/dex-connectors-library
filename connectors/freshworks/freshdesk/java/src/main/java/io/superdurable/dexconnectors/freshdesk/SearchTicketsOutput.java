// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.freshdesk;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** A page of Freshdesk tickets with the provider match count. */
public final class SearchTicketsOutput {
    /** Matching tickets without descriptions. */
    public final List<Ticket> tickets;

    /** Provider count before requester filtering. */
    public final long totalMatched;

    /** Next page or zero if there is none. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int nextPage;

    /** Construct the SearchTicketsOutput value. */
    @JsonCreator
    public SearchTicketsOutput(
            @JsonProperty("tickets") List<Ticket> tickets,
            @JsonProperty("totalMatched") long totalMatched,
            @JsonProperty("nextPage") int nextPage) {
        this.tickets =
                tickets == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(tickets));
        this.totalMatched = totalMatched;
        this.nextPage = nextPage;
    }
}
