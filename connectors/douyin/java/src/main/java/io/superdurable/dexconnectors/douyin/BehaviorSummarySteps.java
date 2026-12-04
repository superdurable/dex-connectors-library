// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.douyin;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Douyin. */
public final class BehaviorSummarySteps {
    private BehaviorSummarySteps() {}

    /** Concrete Dex Step input for a GetBehaviorSummary result. */
    public static final class GetBehaviorSummaryResult
            extends QueryResult<GetBehaviorSummaryOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetBehaviorSummaryResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetBehaviorSummaryOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetBehaviorSummary query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            GetBehaviorSummaryInput,
                            GetBehaviorSummaryOutput,
                            GetBehaviorSummaryResult>
                    newGetBehaviorSummaryStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetBehaviorSummaryInput, GetBehaviorSummaryOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetBehaviorSummaryInput> mapInput) {
        if (!"douyin".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Douyin connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetBehaviorSummaryResult::new);
    }
}
