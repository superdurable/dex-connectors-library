// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.huaweicloud;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for HuaweiCloud. */
public final class HuaweiCloudSteps {
    private HuaweiCloudSteps() {}

    /** Concrete Dex Step input for a ListAccessibleProjects result. */
    public static final class ListAccessibleProjectsResult
            extends QueryResult<ListAccessibleProjectsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListAccessibleProjectsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListAccessibleProjectsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the ListAccessibleProjects query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListAccessibleProjectsInput,
                            ListAccessibleProjectsOutput,
                            ListAccessibleProjectsResult>
                    newListAccessibleProjectsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListAccessibleProjectsInput, ListAccessibleProjectsOutput>
                                    operation,
                            ConnectionRef connection,
                            Function<I, ListAccessibleProjectsInput> mapInput) {
        if (!"huaweicloud".equals(connection.getProvider())) {
            throw new IllegalArgumentException("HuaweiCloud connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListAccessibleProjectsResult::new);
    }
}
