// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.easyapi;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for EasyAPI. */
public final class EasyAPISteps {
    private EasyAPISteps() {}

    /** Concrete Dex Step input for a QueryShop result. */
    public static final class QueryShopResult extends QueryResult<ShopResult> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public QueryShopResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ShopResult value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the QueryShop query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, QueryShopInput, ShopResult, QueryShopResult>
                    newQueryShopStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<QueryShopInput, ShopResult> operation,
                            ConnectionRef connection,
                            Function<I, QueryShopInput> mapInput) {
        if (!"easyapi".equals(connection.getProvider())) {
            throw new IllegalArgumentException("EasyAPI connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                QueryShopResult::new);
    }
}
