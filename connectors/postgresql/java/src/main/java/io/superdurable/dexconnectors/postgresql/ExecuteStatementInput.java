// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.postgresql;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.annotation.JsonDeserialize;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** One transactional PostgreSQL statement with its positional bind values. */
public final class ExecuteStatementInput {
    /** Application-authored SQL with positional placeholders and optional RETURNING. */
    public final String statement;
    /** Values for the positional placeholders in order. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<JsonNode> parameters;
    /** Final placeholder for the stable Call ID. Zero omits the key. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final int idempotencyKeyPlaceholder;
    /** Maximum affected rows before rollback, or null for no affected-row limit. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Long maxRowsAffected;

    /**
     * Build the arguments of one write.
     * @param statement application-owned SQL text
     * @param parameters bind values, or null for no supplied values
     * @param idempotencyKeyPlaceholder zero or one more than the number of supplied values
     * @param maxRowsAffected nonnegative row limit or null for no limit
     */
    @JsonCreator
    public ExecuteStatementInput(@JsonProperty("statement") String statement,
            @JsonProperty("parameters") @JsonDeserialize(using = ExactJson.Parameters.class) List<JsonNode> parameters,
            @JsonProperty("idempotencyKeyPlaceholder") int idempotencyKeyPlaceholder,
            @JsonProperty("maxRowsAffected") Long maxRowsAffected) {
        this.statement = statement;
        this.parameters = parameters == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(parameters));
        this.idempotencyKeyPlaceholder = idempotencyKeyPlaceholder;
        this.maxRowsAffected = maxRowsAffected;
    }
}
