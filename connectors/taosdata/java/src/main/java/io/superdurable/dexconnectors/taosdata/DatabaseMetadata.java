// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.taosdata;

import com.fasterxml.jackson.annotation.*;

/** One database returned by TDengine Cloud. */
public final class DatabaseMetadata {
    /** Database name. */
    public final String name;

    /** Nonnegative number of tables. */
    public final long tableCount;

    /** Provider-reported database status. */
    public final String status;

    /** Restore one database metadata row. */
    @JsonCreator
    public DatabaseMetadata(
            @JsonProperty("name") String name,
            @JsonProperty("tableCount") long tableCount,
            @JsonProperty("status") String status) {
        this.name = name;
        this.tableCount = tableCount;
        this.status = status;
    }
}
