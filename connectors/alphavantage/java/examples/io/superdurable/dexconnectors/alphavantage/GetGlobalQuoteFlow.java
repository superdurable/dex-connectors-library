// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the latest quote for a ticker. */
public final class GetGlobalQuoteFlow implements Flow<StockInput> {
    private final QueryStep<StockInput, StockInput, GlobalQuoteOutput, GetGlobalQuoteResult> query;
    private final ReturnGlobalQuoteOutput complete = new ReturnGlobalQuoteOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public GetGlobalQuoteFlow(Query<StockInput, GlobalQuoteOutput> operation) {
        query =
                new QueryStep<StockInput, StockInput, GlobalQuoteOutput, GetGlobalQuoteResult>(
                        AlphaVantageSteps.newGetGlobalQuoteStep(
                                        "GetGlobalQuote",
                                        StockInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Read the latest quote for a ticker."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnGlobalQuoteOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageGetGlobalQuote";
    }

    @Override
    public StepList<StockInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alphavantage group-label:"AlphaVantage"
    // dex:explanation text:"Return the selected AlphaVantage result."
    public static final class ReturnGlobalQuoteOutput implements Step<GetGlobalQuoteResult> {
        @Override
        public Class<GetGlobalQuoteResult> getInputType() {
            return GetGlobalQuoteResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetGlobalQuoteResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
