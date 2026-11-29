// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.webflow;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Webflow. */
public final class WebflowSteps {
    private WebflowSteps() {}

    /** Concrete Dex Step input for a ListCollections result. */
    public static final class ListCollectionsResult extends QueryResult<ListCollectionsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCollectionsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListCollectionsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListCollections query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListCollectionsInput, ListCollectionsOutput, ListCollectionsResult>
                    newListCollectionsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCollectionsInput, ListCollectionsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListCollectionsInput> mapInput) {
        validateBinding(connection, operation, "listCollections");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCollectionsResult::new);
    }

    /** Concrete Dex Step input for a GetCollection result. */
    public static final class GetCollectionResult extends QueryResult<GetCollectionOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCollectionResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetCollectionOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCollection query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetCollectionInput, GetCollectionOutput, GetCollectionResult>
                    newGetCollectionStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCollectionInput, GetCollectionOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetCollectionInput> mapInput) {
        validateBinding(connection, operation, "getCollection");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCollectionResult::new);
    }

    /** Concrete Dex Step input for a ListCollectionItems result. */
    public static final class ListCollectionItemsResult
            extends QueryResult<ListCollectionItemsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListCollectionItemsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListCollectionItemsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListCollectionItems query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListCollectionItemsInput,
                            ListCollectionItemsOutput,
                            ListCollectionItemsResult>
                    newListCollectionItemsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCollectionItemsInput, ListCollectionItemsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListCollectionItemsInput> mapInput) {
        validateBinding(connection, operation, "listCollectionItems");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListCollectionItemsResult::new);
    }

    /** Concrete Dex Step input for a GetCollectionItem result. */
    public static final class GetCollectionItemResult extends QueryResult<GetCollectionItemOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetCollectionItemResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetCollectionItemOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetCollectionItem query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetCollectionItemInput,
                            GetCollectionItemOutput,
                            GetCollectionItemResult>
                    newGetCollectionItemStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCollectionItemInput, GetCollectionItemOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetCollectionItemInput> mapInput) {
        validateBinding(connection, operation, "getCollectionItem");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCollectionItemResult::new);
    }

    /** Concrete Dex Step input for a ListLiveCollectionItems result. */
    public static final class ListLiveCollectionItemsResult
            extends QueryResult<ListCollectionItemsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListLiveCollectionItemsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListCollectionItemsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListLiveCollectionItems query to a named connection and configure its branch
     * targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListCollectionItemsInput,
                            ListCollectionItemsOutput,
                            ListLiveCollectionItemsResult>
                    newListLiveCollectionItemsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListCollectionItemsInput, ListCollectionItemsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListCollectionItemsInput> mapInput) {
        validateBinding(connection, operation, "listLiveCollectionItems");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListLiveCollectionItemsResult::new);
    }

    /** Concrete Dex Step input for a GetLiveCollectionItem result. */
    public static final class GetLiveCollectionItemResult
            extends QueryResult<GetCollectionItemOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetLiveCollectionItemResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetCollectionItemOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetLiveCollectionItem query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetCollectionItemInput,
                            GetCollectionItemOutput,
                            GetLiveCollectionItemResult>
                    newGetLiveCollectionItemStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetCollectionItemInput, GetCollectionItemOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetCollectionItemInput> mapInput) {
        validateBinding(connection, operation, "getLiveCollectionItem");
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetLiveCollectionItemResult::new);
    }

    private static void validateBinding(
            ConnectionRef connection, Query<?, ?> operation, String operationId) {
        if (!"webflow".equals(connection.getProvider()))
            throw new IllegalArgumentException("Webflow connection provider is invalid");
        if (!new OperationRef("webflow", operationId).equals(operation.definition().getOperation()))
            throw new IllegalArgumentException("Webflow operation differs from the Step factory");
    }
}
