// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.bocha;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Bocha. */
public final class WebResultSteps {
    private WebResultSteps() {}

    /** Concrete Dex Step input for a SearchWeb result. */
    public static final class SearchWebResult extends QueryResult<SearchWebOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public SearchWebResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SearchWebOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the SearchWeb query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, SearchWebInput, SearchWebOutput, SearchWebResult>
                    newSearchWebStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SearchWebInput, SearchWebOutput> operation,
                            ConnectionRef connection,
                            Function<I, SearchWebInput> mapInput) {
        if (!"bocha".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Bocha connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchWebResult::new);
    }
}
