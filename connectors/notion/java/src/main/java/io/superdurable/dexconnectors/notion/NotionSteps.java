// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.notion;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.ConnectionRef;
import io.superdurable.dexconnectors.sdk.Failure;
import io.superdurable.dexconnectors.sdk.Mutation;
import io.superdurable.dexconnectors.sdk.MutationResult;
import io.superdurable.dexconnectors.sdk.MutationStep;
import io.superdurable.dexconnectors.sdk.Query;
import io.superdurable.dexconnectors.sdk.QueryResult;
import io.superdurable.dexconnectors.sdk.QueryStep;
import io.superdurable.dexconnectors.sdk.Receipt;
import io.superdurable.dexconnectors.sdk.StepAnnotations;
import java.util.function.Function;

/** Operation-specific Dex Steps for Notion. */
public final class NotionSteps {
    private NotionSteps() {}

    /** Concrete Dex Step input for a completed search. */
    public static final class SearchResult extends QueryResult<SearchOutput> {
        /** Restore the chosen search branch and its receipt from Dex. */
        @JsonCreator
        public SearchResult(@JsonProperty("branch") String branch, @JsonProperty("value") SearchOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Concrete Dex Step input for a completed page read. */
    public static final class GetPageResult extends QueryResult<GetPageOutput> {
        /** Restore the chosen branch, page output, and receipt from Dex. */
        @JsonCreator
        public GetPageResult(@JsonProperty("branch") String branch, @JsonProperty("value") GetPageOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Concrete Dex Step input for a completed database query. */
    public static final class QueryDatabaseResult extends QueryResult<QueryDatabaseOutput> {
        /** Restore the chosen branch, rows and receipt from Dex. */
        @JsonCreator
        public QueryDatabaseResult(@JsonProperty("branch") String branch, @JsonProperty("value") QueryDatabaseOutput value,
                @JsonProperty("receipt") Receipt receipt, @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Concrete Dex Step input for a completed page property update. */
    public static final class UpdatePagePropertiesResult extends MutationResult<UpdatePagePropertiesOutput> {
        /** Restore the chosen branch, updated page, and receipt from Dex. */
        @JsonCreator
        public UpdatePagePropertiesResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") UpdatePagePropertiesOutput value, @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Concrete Dex Step input for a completed page creation. */
    public static final class CreatePageResult extends MutationResult<CreatePageOutput> {
        /** Restore the chosen branch, created page, and receipt from Dex. */
        @JsonCreator
        public CreatePageResult(@JsonProperty("branch") String branch,
                @JsonProperty("value") CreatePageOutput value, @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind search to a named Notion connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, SearchInput, SearchOutput, SearchResult> newSearchStep(
            String stepType, Class<I> inputType, StepAnnotations annotations, Query<SearchInput, SearchOutput> operation,
            ConnectionRef connection, Function<I, SearchInput> mapInput) {
        if (!NotionClient.ID.equals(connection.getProvider())) throw new IllegalArgumentException("Notion connection provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, SearchResult::new);
    }

    /** Bind the getPage Query to a named Notion connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, GetPageInput, GetPageOutput, GetPageResult> newGetPageStep(
            String stepType, Class<I> inputType, StepAnnotations annotations, Query<GetPageInput, GetPageOutput> operation,
            ConnectionRef connection, Function<I, GetPageInput> mapInput) {
        if (!NotionClient.ID.equals(connection.getProvider())) throw new IllegalArgumentException("Notion connection provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetPageResult::new);
    }

    /** Bind the database Query to a Notion connection and configure its branch targets. */
    public static <I> QueryStep.ConfigBuilder<I, QueryDatabaseInput, QueryDatabaseOutput, QueryDatabaseResult> newQueryDatabaseStep(
            String stepType, Class<I> inputType, StepAnnotations annotations,
            Query<QueryDatabaseInput, QueryDatabaseOutput> operation, ConnectionRef connection,
            Function<I, QueryDatabaseInput> mapInput) {
        if (!NotionClient.ID.equals(connection.getProvider())) throw new IllegalArgumentException("Notion connection provider differs");
        return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                QueryDatabaseResult::new);
    }

    /** Bind the page property Mutation to a Notion connection and configure its branch targets. */
    public static <I> MutationStep.ConfigBuilder<I, UpdatePagePropertiesInput, UpdatePagePropertiesOutput,
            UpdatePagePropertiesResult> newUpdatePagePropertiesStep(
            String stepType, Class<I> inputType, StepAnnotations annotations,
            Mutation<UpdatePagePropertiesInput, UpdatePagePropertiesOutput> operation, ConnectionRef connection,
            Function<I, UpdatePagePropertiesInput> mapInput) {
        if (!NotionClient.ID.equals(connection.getProvider()))
            throw new IllegalArgumentException("Notion connection provider differs");
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput,
                UpdatePagePropertiesResult::new);
    }

    /** Bind the create-page Mutation to a Notion connection and configure its branch targets. */
    public static <I> MutationStep.ConfigBuilder<I, CreatePageInput, CreatePageOutput, CreatePageResult> newCreatePageStep(
            String stepType, Class<I> inputType, StepAnnotations annotations,
            Mutation<CreatePageInput, CreatePageOutput> operation, ConnectionRef connection,
            Function<I, CreatePageInput> mapInput) {
        if (!NotionClient.ID.equals(connection.getProvider()))
            throw new IllegalArgumentException("Notion connection provider differs");
        return MutationStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, CreatePageResult::new);
    }
}
