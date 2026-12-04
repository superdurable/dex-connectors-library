// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.coda;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Coda. */
public final class CodaSteps {
    private CodaSteps() {}

    /** Concrete Dex Step input for a ListDocs result. */
    public static final class ListDocsResult extends QueryResult<DocsPage> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListDocsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DocsPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListDocs query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListDocsInput, DocsPage, ListDocsResult> newListDocsStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<ListDocsInput, DocsPage> operation,
                    ConnectionRef connection,
                    Function<I, ListDocsInput> mapInput) {
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListDocsResult::new);
    }

    /** Concrete Dex Step input for a GetDoc result. */
    public static final class GetDocResult extends QueryResult<Doc> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetDocResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Doc value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetDoc query to a named connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetDocInput, Doc, GetDocResult> newGetDocStep(
            String stepType,
            Class<I> inputType,
            StepAnnotations annotations,
            Query<GetDocInput, Doc> operation,
            ConnectionRef connection,
            Function<I, GetDocInput> mapInput) {
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetDocResult::new);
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
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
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

    /** Concrete Dex Step input for a GetTable result. */
    public static final class GetTableResult extends QueryResult<Table> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTableResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") Table value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTable query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTableInput, Table, GetTableResult> newGetTableStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetTableInput, Table> operation,
                    ConnectionRef connection,
                    Function<I, GetTableInput> mapInput) {
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTableResult::new);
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
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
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

    /** Concrete Dex Step input for a ListRows result. */
    public static final class ListRowsResult extends QueryResult<ListRowsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListRowsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListRowsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListRows query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListRowsInput, ListRowsOutput, ListRowsResult>
                    newListRowsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListRowsInput, ListRowsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListRowsInput> mapInput) {
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListRowsResult::new);
    }

    /** Concrete Dex Step input for a GetRow result. */
    public static final class GetRowResult extends QueryResult<GetRowOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetRowResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetRowOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetRow query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetRowInput, GetRowOutput, GetRowResult> newGetRowStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetRowInput, GetRowOutput> operation,
                    ConnectionRef connection,
                    Function<I, GetRowInput> mapInput) {
        if (!"coda".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Coda connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetRowResult::new);
    }
}
