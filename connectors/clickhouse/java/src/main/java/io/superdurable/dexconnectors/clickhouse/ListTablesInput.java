// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** ListTablesInput selects the non-secret ClickHouse database to inspect. */
public final class ListTablesInput {
    /** Database is the exact database name shown by SHOW DATABASES. */
    public final String database;

    /** Construct the ListTablesInput wire value. */
    @JsonCreator
    public ListTablesInput(@JsonProperty("database") String database) {
        this.database = database == null ? "" : database;
    }
}
