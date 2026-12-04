// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT
package io.superdurable.dexconnectors.snowflake;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.*;

/**
 * One SQL statement with positional parameters, submitted with MULTI_STATEMENT_COUNT set to one.
 */
public final class SubmitStatementInput {
    /** Application-authored SQL text with question-mark placeholders. */
    public final String statement;

    /** Ordered bind values. Null binds SQL NULL. */
    @com.fasterxml.jackson.databind.annotation.JsonSerialize(
            contentUsing = StatementParameterJson.Encoder.class)
    @com.fasterxml.jackson.databind.annotation.JsonDeserialize(
            contentUsing = StatementParameterJson.Decoder.class)
    public final List<?> parameters;

    /** Construct an input, preserving parameter order. An omitted parameter list is empty. */
    @JsonCreator
    public SubmitStatementInput(
            @JsonProperty("statement") String statement,
            @JsonProperty("parameters") List<?> parameters) {
        this.statement = statement;
        this.parameters =
                parameters == null
                        ? Collections.emptyList()
                        : Collections.unmodifiableList(new ArrayList<>(parameters));
    }
}
