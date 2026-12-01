// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.sqlserver;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Operation-specific factories for SQL Server Steps. */
public final class SqlServerSteps {
    private SqlServerSteps() {}

    /**
     * Bind the query to a SQL Server connection.
     * @param <Input> the application's Step input type
     * @param stepType registered Step identity
     * @param inputType application's Step input class
     * @param annotations group and explanation
     * @param operation query implementation
     * @param connection static SQL Server connection
     * @param mapInput maps the application's input to SQL and bind values
     * @return builder for the Step and its branch targets
     */
    public static <Input> QueryStep.ConfigBuilder<Input, QueryRowsInput, RowSet, QueryRowsResult>
            newQueryRowsStep(String stepType, Class<Input> inputType, StepAnnotations annotations,
                    Query<QueryRowsInput, RowSet> operation, ConnectionRef connection,
                    Function<Input, QueryRowsInput> mapInput) {
        if (!"microsoft-sql-server".equals(connection.getProvider())) {
            throw new IllegalArgumentException("SQL Server connection provider differs");
        }
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, QueryRowsResult::new);
    }

    /** Deserializable Step result for {@code query} branches. */
    public static final class QueryRowsResult extends QueryResult<RowSet> {
        /**
         * Construct a typed branch result.
         * @param branch declared branch ID
         * @param value returned rows, or null for a connector defect
         * @param receipt completed call receipt
         * @param failure optional safe failure metadata
         */
        @JsonCreator
        public QueryRowsResult(@JsonProperty("branch") String branch, @JsonProperty("value") RowSet value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }
}
