// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Counts of rows affected by a DML statement. */
public final class StatementStats {
    /** Rows inserted. */
    public final long rowsInserted;

    /** Rows updated. */
    public final long rowsUpdated;

    /** Rows deleted. */
    public final long rowsDeleted;

    /** Duplicate rows updated. */
    public final long duplicateRowsUpdated;

    /** Construct the durable wire value. */
    @JsonCreator
    public StatementStats(
            @JsonProperty("rowsInserted") long rowsInserted,
            @JsonProperty("rowsUpdated") long rowsUpdated,
            @JsonProperty("rowsDeleted") long rowsDeleted,
            @JsonProperty("duplicateRowsUpdated") long duplicateRowsUpdated) {
        this.rowsInserted = rowsInserted;
        this.rowsUpdated = rowsUpdated;
        this.rowsDeleted = rowsDeleted;
        this.duplicateRowsUpdated = duplicateRowsUpdated;
    }
}
