// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListTimeEntriesInput selects a Harvest time-entry page; Cursor comes from the prior result. */
public final class ListTimeEntriesInput {
    /** Cursor is the opaque token from the prior page; blank selects the first. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage caps records in one page; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** Construct the Harvest ListTimeEntriesInput value. */
    @JsonCreator
    public ListTimeEntriesInput(
            @JsonProperty("cursor") String cursor, @JsonProperty("perPage") long perPage) {
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
    }
}
