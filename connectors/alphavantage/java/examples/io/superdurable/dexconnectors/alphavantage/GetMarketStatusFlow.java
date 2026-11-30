// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read trading venue status by region. */
public final class GetMarketStatusFlow implements Flow<MarketStatusInput> {
    private final QueryStep<
                    MarketStatusInput, MarketStatusInput, MarketStatusOutput, GetMarketStatusResult>
            query;
    private final ReturnMarketStatusOutput complete = new ReturnMarketStatusOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public GetMarketStatusFlow(Query<MarketStatusInput, MarketStatusOutput> operation) {
        query =
                new QueryStep<
                        MarketStatusInput,
                        MarketStatusInput,
                        MarketStatusOutput,
                        GetMarketStatusResult>(
                        AlphaVantageSteps.newGetMarketStatusStep(
                                        "GetMarketStatus",
                                        MarketStatusInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Read trading venue status by region."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnMarketStatusOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageGetMarketStatus";
    }

    @Override
    public StepList<MarketStatusInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alphavantage group-label:"AlphaVantage"
    // dex:explanation text:"Return the selected AlphaVantage result."
    public static final class ReturnMarketStatusOutput implements Step<GetMarketStatusResult> {
        @Override
        public Class<GetMarketStatusResult> getInputType() {
            return GetMarketStatusResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetMarketStatusResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
