// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Search ticker symbols by keyword. */
public final class SearchSymbolsFlow implements Flow<SymbolSearchInput> {
    private final QueryStep<
                    SymbolSearchInput, SymbolSearchInput, SymbolSearchOutput, SearchSymbolsResult>
            query;
    private final ReturnSymbolSearchOutput complete = new ReturnSymbolSearchOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public SearchSymbolsFlow(Query<SymbolSearchInput, SymbolSearchOutput> operation) {
        query =
                new QueryStep<
                        SymbolSearchInput,
                        SymbolSearchInput,
                        SymbolSearchOutput,
                        SearchSymbolsResult>(
                        AlphaVantageSteps.newSearchSymbolsStep(
                                        "SearchSymbols",
                                        SymbolSearchInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Search ticker symbols by keyword."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnSymbolSearchOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageSearchSymbols";
    }

    @Override
    public StepList<SymbolSearchInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alphavantage group-label:"AlphaVantage"
    // dex:explanation text:"Return the selected AlphaVantage result."
    public static final class ReturnSymbolSearchOutput implements Step<SearchSymbolsResult> {
        @Override
        public Class<SearchSymbolsResult> getInputType() {
            return SearchSymbolsResult.class;
        }

        @Override
        public StepDecision execute(Context context, SearchSymbolsResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
