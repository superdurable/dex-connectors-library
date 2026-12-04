// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.pingcap;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for PingCAP. */
public final class PingCAPSteps {
    private PingCAPSteps() {}

    /** Concrete Dex Step input for a ListProjects result. */
    public static final class ListProjectsResult extends QueryResult<ListProjectsOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public ListProjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListProjectsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListProjects query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound PingCAP operation.
     * @param connection Reference to the project’s PingCAP connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListProjectsInput, ListProjectsOutput, ListProjectsResult>
                    newListProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListProjectsInput, ListProjectsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListProjectsInput> mapInput) {
        if (!"pingcap".equals(connection.getProvider())) {
            throw new IllegalArgumentException("PingCAP connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListProjectsResult::new);
    }
}
