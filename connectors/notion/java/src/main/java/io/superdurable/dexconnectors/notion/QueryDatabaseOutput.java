// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One page of matching rows and its continuation state. */
public final class QueryDatabaseOutput {
    /** The resolved data source. Reuse it to skip the database lookup. */
    public final String dataSourceId;
    /** Matching rows in Notion's order. */
    public final List<NotionPage> pages;
    /** Continuation cursor when another page exists. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String nextCursor;
    /** Whether the provider reports more rows. */
    public final boolean hasMore;
    /** Whether Notion stopped at its query limit. Narrow the filter to read beyond it. */
    public final boolean resultLimitReached;

    /** Restore the page of rows and pagination metadata. */
    @JsonCreator
    public QueryDatabaseOutput(@JsonProperty("dataSourceId") String dataSourceId,
            @JsonProperty("pages") List<NotionPage> pages, @JsonProperty("nextCursor") String nextCursor,
            @JsonProperty("hasMore") boolean hasMore, @JsonProperty("resultLimitReached") boolean resultLimitReached) {
        this.dataSourceId = NotionRecords.empty(dataSourceId);
        this.pages = pages == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(pages));
        this.nextCursor = NotionRecords.empty(nextCursor);
        this.hasMore = hasMore;
        this.resultLimitReached = resultLimitReached;
    }
}
