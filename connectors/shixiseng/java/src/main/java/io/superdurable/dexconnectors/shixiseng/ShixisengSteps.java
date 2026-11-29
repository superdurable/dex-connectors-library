// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shixiseng;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Shixiseng. */
public final class ShixisengSteps {
    private ShixisengSteps() {}

    /** Concrete Dex Step input for a ListIndustries result. */
    public static final class ListIndustriesResult extends QueryResult<ListIndustriesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListIndustriesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListIndustriesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListIndustries query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, ListIndustriesInput, ListIndustriesOutput, ListIndustriesResult>
                    newListIndustriesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListIndustriesInput, ListIndustriesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListIndustriesInput> mapInput) {
        if (!"shixiseng".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Shixiseng connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListIndustriesResult::new);
    }
}
