// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One page of matching summaries and its submitted CQL. */
public final class SearchPagesOutput {
    /** Exact CQL submitted to Confluence. */
    public final String cql;
    /** Matching page metadata without bodies. */
    public final List<PageSummary> pages;
    /** Cursor for another request with the same filter. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public SearchPagesOutput(
            @JsonProperty("cql") String cql,
            @JsonProperty("pages") List<PageSummary> pages,
            @JsonProperty("nextCursor") String nextCursor) {
        this.cql = cql == null ? "" : cql;
        this.pages = pages == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(pages));
        this.nextCursor = nextCursor == null ? "" : nextCursor;
    }
}
