// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListEstimatesInput selects one cursor-paginated estimate page. */
public final class ListEstimatesInput {
    /** Cursor is the opaque cursor returned by the prior page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage is from 1 to 2000; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** ClientID optionally restricts estimates to one client. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long clientId;

    /** State optionally selects draft, sent, accepted, or declined estimates. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String state;

    /** Construct the Harvest ListEstimatesInput value. */
    @JsonCreator
    public ListEstimatesInput(
            @JsonProperty("cursor") String cursor,
            @JsonProperty("perPage") long perPage,
            @JsonProperty("clientId") long clientId,
            @JsonProperty("state") String state) {
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
        this.clientId = clientId;
        this.state = state == null ? "" : state;
    }
}
