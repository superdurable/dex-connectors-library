// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.shoplazza;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Shoplazza. */
public final class ShoplazzaSteps {
    private ShoplazzaSteps() {}

    /** Concrete Dex Step input for a GetShop result. */
    public static final class GetShopResult extends QueryResult<GetShopOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetShopResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetShopOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetShop query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetShopInput, GetShopOutput, GetShopResult> newGetShopStep(
                    String stepType,
                    Class<I> inputType,
                    StepAnnotations annotations,
                    Query<GetShopInput, GetShopOutput> operation,
                    ConnectionRef connection,
                    Function<I, GetShopInput> mapInput) {
        if (!"shoplazza".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Shoplazza connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetShopResult::new);
    }
}
