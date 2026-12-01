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

/** One application-authored SQL statement with optional positional bind values. */
public final class QueryRowsInput {
    /** One SELECT or WITH statement with positional @p1 through @pN placeholders. */
    public final String statement;
    /** Bind values, with JSON null for SQL NULL. Strings preserve exact decimal text. Binary nodes bind raw bytes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final List<JsonNode> parameters;

    /**
     * Build a query with positional bind values.
     * @param statement application-owned SQL text
     * @param parameters bind values in order, or null for no values
     */
    @JsonCreator
    public QueryRowsInput(@JsonProperty("statement") String statement,
            @JsonProperty("parameters") @JsonDeserialize(using = ExactJson.Parameters.class) List<JsonNode> parameters) {
        this.statement = statement;
        this.parameters = parameters == null ? Collections.emptyList()
                : Collections.unmodifiableList(new ArrayList<>(parameters));
    }
}
