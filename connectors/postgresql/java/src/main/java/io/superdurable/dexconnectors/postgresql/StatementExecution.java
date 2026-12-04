// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/** Command tag, affected row count, and bounded RETURNING rows from a committed write. */
public final class StatementExecution {
    /** Command name such as INSERT or UPDATE. */
    public final String command;
    /** Number of affected rows reported by PostgreSQL. */
    public final long rowsAffected;
    /** RETURNING columns in statement order. */
    public final List<RowSet.Column> columns;
    /** RETURNING rows keyed by provider column name. */
    public final List<Map<String, JsonNode>> rows;

    /**
     * Build the recorded command outcome.
     * @param command command name or an empty string for an unconfirmed write
     * @param rowsAffected number of affected rows
     * @param columns metadata in statement order
     * @param rows decoded RETURNING rows
     */
    @JsonCreator
    public StatementExecution(@JsonProperty("command") String command,
            @JsonProperty("rowsAffected") long rowsAffected,
            @JsonProperty("columns") List<RowSet.Column> columns,
            @JsonProperty("rows") @JsonDeserialize(using = ExactJson.Rows.class) List<Map<String, JsonNode>> rows) {
        this.command = command;
        this.rowsAffected = rowsAffected;
        this.columns = Collections.unmodifiableList(new ArrayList<>(columns));
        this.rows = Collections.unmodifiableList(new ArrayList<>(rows));
    }

    static StatementExecution empty() {
        return new StatementExecution("", 0, Collections.emptyList(), Collections.emptyList());
    }
}
