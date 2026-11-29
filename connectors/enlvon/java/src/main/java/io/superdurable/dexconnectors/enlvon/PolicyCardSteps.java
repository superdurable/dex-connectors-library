// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.enlvon;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Enlvon. */
public final class PolicyCardSteps {
    private PolicyCardSteps() {}

    /** Concrete Dex Step input for a SearchPolicies result. */
    public static final class SearchPoliciesResult extends QueryResult<SearchPoliciesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchPoliciesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SearchPoliciesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchPolicies query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, SearchPoliciesInput, SearchPoliciesOutput, SearchPoliciesResult>
                    newSearchPoliciesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchPoliciesInput, SearchPoliciesOutput> operation,
                            ConnectionRef connection,
                            Function<I, SearchPoliciesInput> mapInput) {
        if (!"enlvon".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Enlvon connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchPoliciesResult::new);
    }
}
