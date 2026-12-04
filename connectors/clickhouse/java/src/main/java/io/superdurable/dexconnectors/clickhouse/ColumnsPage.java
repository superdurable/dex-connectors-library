// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ColumnsPage contains at most 100 columns in table position order. */
public final class ColumnsPage {
    /** Database is the inspected database. */
    public final String database;

    /** Table is the inspected table. */
    public final String table;

    /** Columns are the first 100 column definitions. */
    public final List<Column> columns;

    /** HasMore indicates that another column exists after this page. */
    public final boolean hasMore;

    /** Construct the ColumnsPage wire value. */
    @JsonCreator
    public ColumnsPage(
            @JsonProperty("database") String database,
            @JsonProperty("table") String table,
            @JsonProperty("columns") List<Column> columns,
            @JsonProperty("hasMore") boolean hasMore) {
        this.database = database == null ? "" : database;
        this.table = table == null ? "" : table;
        this.columns = columns == null ? Collections.emptyList() : columns;
        this.hasMore = hasMore;
    }
}
