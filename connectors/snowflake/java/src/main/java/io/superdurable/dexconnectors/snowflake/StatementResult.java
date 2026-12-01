// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.*;

import java.util.*;

/** One bounded result partition or the submitted statement status. */
public final class StatementResult {
    /** Handle of the statement. */
    public final String statementHandle;

    /** Ordered result column metadata. */
    public final List<Column> columns;

    /** Rows keyed by column name. */
    @com.fasterxml.jackson.databind.annotation.JsonDeserialize(contentUsing = ExactResultRow.class)
    public final List<Map<String, Object>> rows;

    /** Zero-based partition number. */
    public final int partition;

    /** Number of partitions, reported on partition zero. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int partitionCount;

    /** Total rows across partitions, reported on partition zero. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Long totalRowCount;

    /** Whether any rows exceeded retention limits. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean truncated;

    /** DML counts when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final StatementStats stats;

    /** RFC 3339 creation time when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final String submittedAt;

    /** Construct the durable wire value. */
    @JsonCreator
    public StatementResult(
            @JsonProperty("statementHandle") String statementHandle,
            @JsonProperty("columns") List<Column> columns,
            @JsonProperty("rows") List<Map<String, Object>> rows,
            @JsonProperty("partition") int partition,
            @JsonProperty("partitionCount") int partitionCount,
            @JsonProperty("totalRowCount") Long totalRowCount,
            @JsonProperty("truncated") boolean truncated,
            @JsonProperty("stats") StatementStats stats,
            @JsonProperty("submittedAt") String submittedAt) {
        this.statementHandle = statementHandle == null ? "" : statementHandle;
        this.columns =
                columns == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(columns));
        this.rows =
                rows == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(rows));
        this.partition = partition;
        this.partitionCount = partitionCount;
        this.totalRowCount = totalRowCount;
        this.truncated = truncated;
        this.stats = stats;
        this.submittedAt = submittedAt;
    }
}
