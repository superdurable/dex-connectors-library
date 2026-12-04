// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

/** Read one table row. */
public final class GetRowInput {
    /** Document identifier. */
    public final String docId;

    /** Table or view identifier. */
    public final String tableId;

    /** Row identifier. */
    public final String rowId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetRowInput(
            @JsonProperty("docId") String docId,
            @JsonProperty("tableId") String tableId,
            @JsonProperty("rowId") String rowId) {
        this.docId = docId;
        this.tableId = tableId;
        this.rowId = rowId;
    }
}
