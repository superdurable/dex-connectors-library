// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** Committed write result with the affected row count and optional OUTPUT rows. */
public final class StatementExecution {
    /** OUTPUT row count, or the sum of server update counts when OUTPUT is disabled. */
    public final long rowsAffected;
    /** OUTPUT columns in statement order, or an empty list. */
    public final List<RowSet.Column> columns;
    /** OUTPUT values with the same representation as query rows, or an empty list. */
    public final List<Map<String, JsonNode>> rows;

    /**
     * Create the write result.
     * @param rowsAffected committed row count
     * @param columns OUTPUT metadata
     * @param rows OUTPUT rows
     */
    @JsonCreator
    public StatementExecution(@JsonProperty("rowsAffected") long rowsAffected,
            @JsonProperty("columns") List<RowSet.Column> columns,
            @JsonProperty("rows") @JsonDeserialize(using = ExactJson.Rows.class) List<Map<String, JsonNode>> rows) {
        this.rowsAffected = rowsAffected;
        this.columns = Collections.unmodifiableList(new ArrayList<>(columns));
        this.rows = Collections.unmodifiableList(new ArrayList<>(rows));
    }

    static StatementExecution affected(long count) {
        return new StatementExecution(count, Collections.emptyList(), Collections.emptyList());
    }

    static StatementExecution empty() { return affected(0); }
}
