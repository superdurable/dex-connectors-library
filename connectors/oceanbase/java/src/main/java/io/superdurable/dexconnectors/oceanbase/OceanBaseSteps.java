// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.oceanbase;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for OceanBase. */
public final class OceanBaseSteps {
    private OceanBaseSteps() {}

    /** Concrete Dex Step input for a ListInstances result. */
    public static final class ListInstancesResult extends QueryResult<ListInstancesOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public ListInstancesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListInstancesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListInstances query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound OceanBase operation.
     * @param connection Reference to the project’s OceanBase connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, ListInstancesInput, ListInstancesOutput, ListInstancesResult>
                    newListInstancesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListInstancesInput, ListInstancesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListInstancesInput> mapInput) {
        if (!"oceanbase".equals(connection.getProvider())) {
            throw new IllegalArgumentException("OceanBase connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListInstancesResult::new);
    }
}
