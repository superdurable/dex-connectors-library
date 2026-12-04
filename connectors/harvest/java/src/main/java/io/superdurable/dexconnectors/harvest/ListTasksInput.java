// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListTasksInput selects one cursor-paginated page of tasks. */
public final class ListTasksInput {
    /** Cursor is the opaque cursor returned by the prior page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage is from 1 to 2000; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** IsActive optionally filters by active state. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Boolean isActive;

    /** Construct the Harvest ListTasksInput value. */
    @JsonCreator
    public ListTasksInput(
            @JsonProperty("cursor") String cursor,
            @JsonProperty("perPage") long perPage,
            @JsonProperty("isActive") Boolean isActive) {
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
        this.isActive = isActive;
    }
}
