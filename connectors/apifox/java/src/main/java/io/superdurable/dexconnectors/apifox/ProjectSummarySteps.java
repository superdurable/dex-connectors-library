// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.apifox;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Apifox. */
public final class ProjectSummarySteps {
    private ProjectSummarySteps() {}

    /** Concrete Dex Step input for a GetProjectAPISummary result. */
    public static final class GetProjectAPISummaryResult
            extends QueryResult<GetProjectAPISummaryOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetProjectAPISummaryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetProjectAPISummaryOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetProjectAPISummary query to a named connection and configure its branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetProjectAPISummaryInput,
                            GetProjectAPISummaryOutput,
                            GetProjectAPISummaryResult>
                    newGetProjectAPISummaryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetProjectAPISummaryInput, GetProjectAPISummaryOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetProjectAPISummaryInput> mapInput) {
        if (!"apifox".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Apifox connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetProjectAPISummaryResult::new);
    }
}
