// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListColumnsInput identifies one ClickHouse table without exposing SQL. */
public final class ListColumnsInput {
    /** Database is the exact database name shown by SHOW DATABASES. */
    public final String database;

    /** Table is the exact table name shown by SHOW TABLES. */
    public final String table;

    /** Construct the ListColumnsInput wire value. */
    @JsonCreator
    public ListColumnsInput(
            @JsonProperty("database") String database, @JsonProperty("table") String table) {
        this.database = database == null ? "" : database;
        this.table = table == null ? "" : table;
    }
}
