// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.lixinger;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Lixinger. */
public final class StockCompanySteps {
    private StockCompanySteps() {}

    /** Concrete Dex Step input for a ListStockCompanies result. */
    public static final class ListStockCompaniesResult
            extends QueryResult<ListStockCompaniesOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public ListStockCompaniesResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") ListStockCompaniesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the ListStockCompanies query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            ListStockCompaniesInput,
                            ListStockCompaniesOutput,
                            ListStockCompaniesResult>
                    newListStockCompaniesStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<ListStockCompaniesInput, ListStockCompaniesOutput> operation,
                            ConnectionRef connection,
                            Function<I, ListStockCompaniesInput> mapInput) {
        if (!"lixinger".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Lixinger connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                ListStockCompaniesResult::new);
    }
}
