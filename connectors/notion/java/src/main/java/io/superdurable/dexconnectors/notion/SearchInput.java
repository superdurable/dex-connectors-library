// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select one page of shared Notion pages or data sources by title. */
public final class SearchInput {
    /** Title substring. Blank returns all shared pages and data sources. */
    public final String query;
    /** Either page or data_source. Blank allows both. */
    public final String objectType;
    /** Order by last edit time using ascending or descending. Blank uses relevance. */
    public final String sortDirection;
    /** Results per request from 1 to 100. Zero uses 20. */
    public final long pageSize;
    /** Cursor from the preceding search with the same filters. */
    public final String startCursor;

    /** Supply a title filter, sort and pagination settings. */
    @JsonCreator
    public SearchInput(@JsonProperty("query") String query, @JsonProperty("objectType") String objectType,
            @JsonProperty("sortDirection") String sortDirection, @JsonProperty("pageSize") long pageSize,
            @JsonProperty("startCursor") String startCursor) {
        this.query = NotionRecords.empty(query);
        this.objectType = NotionRecords.empty(objectType);
        this.sortDirection = NotionRecords.empty(sortDirection);
        this.pageSize = pageSize;
        this.startCursor = NotionRecords.empty(startCursor);
    }
}
