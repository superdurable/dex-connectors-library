// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.clickhouse;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for ClickHouse. */
public final class MetadataSteps {
    private MetadataSteps() {}

    /** Concrete Dex Step input for a ListDatabases result. */
    public static final class ListDatabasesResult extends QueryResult<DatabasesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDatabasesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DatabasesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDatabases query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDatabasesInput, DatabasesPage, ListDatabasesResult>
                    newListDatabasesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListDatabasesInput, DatabasesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListDatabasesInput> mapInput) {
        if (!"clickhouse".equals(connection.getProvider())) {
            throw new IllegalArgumentException("ClickHouse connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDatabasesResult::new);
    }

    /** Concrete Dex Step input for a ListTables result. */
    public static final class ListTablesResult extends QueryResult<TablesPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListTablesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") TablesPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListTables query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListTablesInput, TablesPage, ListTablesResult>
                    newListTablesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListTablesInput, TablesPage> operation,
                            ConnectionRef connection,
                            Function<I, ListTablesInput> mapInput) {
        if (!"clickhouse".equals(connection.getProvider())) {
            throw new IllegalArgumentException("ClickHouse connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListTablesResult::new);
    }

    /** Concrete Dex Step input for a ListColumns result. */
    public static final class ListColumnsResult extends QueryResult<ColumnsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListColumnsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ColumnsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListColumns query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListColumnsInput, ColumnsPage, ListColumnsResult>
                    newListColumnsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListColumnsInput, ColumnsPage> operation,
                            ConnectionRef connection,
                            Function<I, ListColumnsInput> mapInput) {
        if (!"clickhouse".equals(connection.getProvider())) {
            throw new IllegalArgumentException("ClickHouse connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListColumnsResult::new);
    }
}
