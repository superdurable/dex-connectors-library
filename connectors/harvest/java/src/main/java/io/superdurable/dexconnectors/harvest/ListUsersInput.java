// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListUsersInput selects one cursor-paginated page of Harvest users. */
public final class ListUsersInput {
    /** Cursor is the opaque cursor from the previous page; blank starts a listing. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage is the page size, from 1 through 2000; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** Construct the Harvest ListUsersInput value. */
    @JsonCreator
    public ListUsersInput(
            @JsonProperty("cursor") String cursor, @JsonProperty("perPage") long perPage) {
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
    }
}
