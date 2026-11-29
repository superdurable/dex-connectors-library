// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.greenhouse;

import com.fasterxml.jackson.annotation.*;

/** Select a page of candidate profiles. */
public final class ListCandidatesInput {
    /** Size for the first page, up to 500. Zero selects the service default. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long pageSize;

    /** Opaque cursor from the previous page, or empty for the first. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String cursor;

    /** Construct the ListCandidatesInput for a Dex Flow. */
    @JsonCreator
    public ListCandidatesInput(
            @JsonProperty("pageSize") long pageSize, @JsonProperty("cursor") String cursor) {
        this.pageSize = pageSize;
        this.cursor = cursor == null ? "" : cursor;
    }
}
