// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Read one page of Notion rows. Choose exactly one of dataSourceId or databaseId. */
public final class QueryDatabaseInput {
    /** Data source ID from Notion's Manage data sources menu. */
    public final String dataSourceId;
    /** A Notion database ID or link. It must contain exactly one data source. */
    public final String databaseId;
    /** Typed filter or null to read every row. */
    public final QueryFilter filter;
    /** Optional list of up to ten sort criteria, in order of precedence. */
    public final List<QuerySort> sorts;
    /** Up to 100 properties to return. An empty list returns every property. */
    public final List<String> properties;
    /** Rows per request from 1 to 100. Zero uses 50. */
    public final long pageSize;
    /** Cursor from a preceding request with the same input. */
    public final String startCursor;

    /** Supply the data source selection and optional filtering, sorting, projection and pagination. */
    @JsonCreator
    public QueryDatabaseInput(@JsonProperty("dataSourceId") String dataSourceId,
            @JsonProperty("databaseId") String databaseId, @JsonProperty("filter") QueryFilter filter,
            @JsonProperty("sorts") List<QuerySort> sorts, @JsonProperty("properties") List<String> properties,
            @JsonProperty("pageSize") long pageSize, @JsonProperty("startCursor") String startCursor) {
        this.dataSourceId = dataSourceId;
        this.databaseId = databaseId;
        this.filter = filter;
        this.sorts = copy(sorts);
        this.properties = copy(properties);
        this.pageSize = pageSize;
        this.startCursor = startCursor;
    }

    private static <T> List<T> copy(List<T> fields) {
        return fields == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(fields));
    }
}
