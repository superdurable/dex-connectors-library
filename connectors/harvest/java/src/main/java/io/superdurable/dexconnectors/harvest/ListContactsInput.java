// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListContactsInput selects a page of Harvest client contacts. */
public final class ListContactsInput {
    /** ClientID optionally restricts results to one client. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long clientId;

    /** Cursor is the opaque cursor returned by the prior page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage is from 1 to 2000; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** Construct the Harvest ListContactsInput value. */
    @JsonCreator
    public ListContactsInput(
            @JsonProperty("clientId") long clientId,
            @JsonProperty("cursor") String cursor,
            @JsonProperty("perPage") long perPage) {
        this.clientId = clientId;
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
    }
}
