// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** Identify a statement and its zero-based result partition. */
public final class GetStatementResultInput {
    /** Handle returned by submitStatement. */
    public final String statementHandle;

    /** Zero-based partition number. */
    public final int partition;

    /** Partition-zero columns required for later partitions. */
    public final List<Column> columns;

    /** Construct the durable wire value. */
    @JsonCreator
    public GetStatementResultInput(
            @JsonProperty("statementHandle") String statementHandle,
            @JsonProperty("partition") int partition,
            @JsonProperty("columns") List<Column> columns) {
        this.statementHandle = statementHandle == null ? "" : statementHandle;
        this.partition = partition;
        this.columns =
                columns == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(columns));
    }
}
