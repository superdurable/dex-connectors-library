// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

/** List one page of tables in a document. */
public final class ListTablesInput {
    /** Document identifier. */
    public final String docId;

    /** Maximum page size, from zero (provider default) to 500. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long limit;

    /** Opaque pagination token. Blank starts at the first page. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String pageToken;

    /** Construct the value used by Dex. */
    @JsonCreator
    public ListTablesInput(
            @JsonProperty("docId") String docId,
            @JsonProperty("limit") long limit,
            @JsonProperty("pageToken") String pageToken) {
        this.docId = docId;
        this.limit = limit;
        this.pageToken = pageToken == null ? "" : pageToken;
    }
}
