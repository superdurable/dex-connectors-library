// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.mysql;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** Affected rows, last insert ID, warning count, and bounded MariaDB RETURNING rows from a committed write. */
public final class StatementExecution {
    /** Number of affected rows reported by MySQL. */
    public final long rowsAffected;
    /** Exact unsigned decimal last insert ID. */
    public final String lastInsertId;
    /** Warning and note count recorded by the provider. */
    public final long warningCount;
    /** RETURNING columns in statement order. */
    public final List<RowSet.Column> columns;
    /** RETURNING rows keyed by provider column name. */
    public final List<Map<String, JsonNode>> rows;

    /**
     * Build the recorded command outcome.
     * @param rowsAffected number of affected rows
     * @param lastInsertId exact unsigned decimal ID or an empty string for an unconfirmed write
     * @param warningCount number of warnings and notes
     * @param columns metadata in statement order
     * @param rows decoded RETURNING rows
     */
    @JsonCreator
    public StatementExecution(@JsonProperty("rowsAffected") long rowsAffected,
            @JsonProperty("lastInsertId") String lastInsertId,
            @JsonProperty("warningCount") long warningCount,
            @JsonProperty("columns") List<RowSet.Column> columns,
            @JsonProperty("rows") @JsonDeserialize(using = ExactJson.Rows.class) List<Map<String, JsonNode>> rows) {
        this.rowsAffected = rowsAffected;
        this.lastInsertId = lastInsertId;
        this.warningCount = warningCount;
        this.columns = Collections.unmodifiableList(new ArrayList<>(columns));
        this.rows = Collections.unmodifiableList(new ArrayList<>(rows));
    }

    static StatementExecution empty() {
        return new StatementExecution(0, "", 0, Collections.emptyList(), Collections.emptyList());
    }
}
