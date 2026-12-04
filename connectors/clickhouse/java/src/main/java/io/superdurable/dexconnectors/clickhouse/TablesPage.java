// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** TablesPage contains at most 100 sorted table names. */
public final class TablesPage {
    /** Database is the database that was inspected. */
    public final String database;

    /** Names contains the first 100 table names in sorted order. */
    public final List<String> names;

    /** HasMore reports whether another table was present after the first 100. */
    public final boolean hasMore;

    /** Construct the TablesPage wire value. */
    @JsonCreator
    public TablesPage(
            @JsonProperty("database") String database,
            @JsonProperty("names") List<String> names,
            @JsonProperty("hasMore") boolean hasMore) {
        this.database = database == null ? "" : database;
        this.names = names == null ? Collections.emptyList() : names;
        this.hasMore = hasMore;
    }
}
