// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ClientPage contains one page of clients and its next cursor. */
public final class ClientPage {
    /** Clients are returned in Harvest's creation-date order. */
    public final List<ClientRecord> clients;

    /** NextCursor is blank on the final page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct the Harvest ClientPage value. */
    @JsonCreator
    public ClientPage(
            @JsonProperty("clients") List<ClientRecord> clients,
            @JsonProperty("nextCursor") String nextCursor) {
        this.clients = clients == null ? Collections.emptyList() : clients;
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
