// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.harvest;

import com.fasterxml.jackson.annotation.*;

/** ListExpensesInput selects one cursor-paginated expense page. */
public final class ListExpensesInput {
    /** Cursor is the opaque cursor returned by the prior page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** PerPage is from 1 to 2000; zero uses 100. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long perPage;

    /** ProjectID optionally filters by project. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long projectId;

    /** Construct the Harvest ListExpensesInput value. */
    @JsonCreator
    public ListExpensesInput(
            @JsonProperty("cursor") String cursor,
            @JsonProperty("perPage") long perPage,
            @JsonProperty("projectId") long projectId) {
        this.cursor = cursor == null ? "" : cursor;
        this.perPage = perPage;
        this.projectId = projectId;
    }
}
