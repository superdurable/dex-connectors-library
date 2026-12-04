// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Application-authored SQL for one transactional write. */
public final class ExecuteStatementInput {
    /** One INSERT, UPDATE, DELETE, MERGE, or WITH statement. Terminate MERGE with a semicolon. */
    public final String statement;
    /** Positional values for @p1 through @pN. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<JsonNode> parameters;
    /** Number of the final placeholder that receives the stable Call ID, or zero to omit it. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int idempotencyKeyPlaceholder;
    /** Roll back if more rows are affected, or null to allow any number. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Long maxRowsAffected;
    /** Return and bound the client-visible OUTPUT rows before committing. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean returnsOutputRows;

    /**
     * Build a write with optional bindings, bounds, and OUTPUT.
     * @param statement application-owned SQL text
     * @param parameters bind values in order, or null for no values
     * @param idempotencyKeyPlaceholder zero or one more than the number of explicit values
     * @param maxRowsAffected maximum rows to commit, or null for no limit
     * @param returnsOutputRows whether the statement returns an OUTPUT result set
     */
    @JsonCreator
    public ExecuteStatementInput(@JsonProperty("statement") String statement,
            @JsonProperty("parameters") @JsonDeserialize(using = ExactJson.Parameters.class) List<JsonNode> parameters,
            @JsonProperty("idempotencyKeyPlaceholder") int idempotencyKeyPlaceholder,
            @JsonProperty("maxRowsAffected") Long maxRowsAffected,
            @JsonProperty("returnsOutputRows") boolean returnsOutputRows) {
        this.statement = statement;
        this.parameters = parameters == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(parameters));
        this.idempotencyKeyPlaceholder = idempotencyKeyPlaceholder;
        this.maxRowsAffected = maxRowsAffected;
        this.returnsOutputRows = returnsOutputRows;
    }
}
