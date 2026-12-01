// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pipedrive;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Typed Dex Step factories for Pipedrive operations. */
public final class PipedriveSteps {
    private PipedriveSteps() {}

    /** Routed Pipedrive getObject result. */
    public static final class GetObjectResult extends QueryResult<CRMObject> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public GetObjectResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CRMObject value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind getObject to the supplied Pipedrive connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetObjectInput, CRMObject, GetObjectResult> newGetObjectStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetObjectInput, CRMObject> query,
                    ConnectionRef connection,
                    Function<I, GetObjectInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                GetObjectResult::new);
    }

    /** Routed Pipedrive searchObjects result. */
    public static final class SearchObjectsResult extends QueryResult<ObjectPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public SearchObjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ObjectPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind searchObjects to the supplied Pipedrive connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchObjectsInput, ObjectPage, SearchObjectsResult>
                    newSearchObjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchObjectsInput, ObjectPage> query,
                            ConnectionRef connection,
                            Function<I, SearchObjectsInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                SearchObjectsResult::new);
    }

    /** Routed Pipedrive listObjects result. */
    public static final class ListObjectsResult extends QueryResult<ObjectPage> {
        /** Restore the routed result from Dex. */
        @JsonCreator
        public ListObjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ObjectPage value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind listObjects to the supplied Pipedrive connection and application Step identity. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListObjectsInput, ObjectPage, ListObjectsResult>
                    newListObjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListObjectsInput, ObjectPage> query,
                            ConnectionRef connection,
                            Function<I, ListObjectsInput> mapInput) {
        requireProvider(connection);
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                query,
                connection,
                mapInput,
                ListObjectsResult::new);
    }

    private static void requireProvider(ConnectionRef connection) {
        if (!"pipedrive".equals(connection.getProvider()))
            throw new IllegalArgumentException("Pipedrive connection provider differs");
    }
}
