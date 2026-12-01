// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.miro;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.annotation.JsonInclude;

/** Selects one page of accessible boards. */
public final class ListBoardsInput {
    /** Optional name or description search. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String query;
    /** Zero-based page start. */
    public final long offset;
    /** Board count from 1 to 50. */
    public final long limit;

    /**
     * Construct this value from its Miro fields.
     *
     * @param query Optional name or description search.
     * @param offset Zero-based page start.
     * @param limit Board count from 1 to 50.
     */
    @JsonCreator
    public ListBoardsInput(
            @JsonProperty("query") String query,
            @JsonProperty("offset") long offset,
            @JsonProperty("limit") long limit) {
        this.query = query == null ? "" : query;
        this.offset = offset;
        this.limit = limit;
    }
}
