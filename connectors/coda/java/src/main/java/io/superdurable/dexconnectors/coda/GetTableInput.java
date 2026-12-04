// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

/** Read one table identity. */
public final class GetTableInput {
    /** Document identifier. */
    public final String docId;

    /** Table or view identifier. */
    public final String tableId;

    /** Construct the value used by Dex. */
    @JsonCreator
    public GetTableInput(
            @JsonProperty("docId") String docId, @JsonProperty("tableId") String tableId) {
        this.docId = docId;
        this.tableId = tableId;
    }
}
