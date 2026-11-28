// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.jushuitan;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Jushuitan. */
public final class ShopSteps {
    private ShopSteps() {}

    /** Concrete Dex Step input for a ListShops result. */
    public static final class ListShopsResult extends QueryResult<ListShopsOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListShopsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListShopsOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListShops query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, ListShopsInput, ListShopsOutput, ListShopsResult>
                    newListShopsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListShopsInput, ListShopsOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListShopsInput> mapInput) {
        if (!"jushuitan".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Jushuitan connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListShopsResult::new);
    }
}
