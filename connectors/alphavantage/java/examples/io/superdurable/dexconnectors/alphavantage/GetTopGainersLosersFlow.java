// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the leading US market movers. */
public final class GetTopGainersLosersFlow implements Flow<MarketMoversInput> {
    private final QueryStep<
                    MarketMoversInput,
                    MarketMoversInput,
                    MarketMoversOutput,
                    GetTopGainersLosersResult>
            query;
    private final ReturnMarketMoversOutput complete = new ReturnMarketMoversOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public GetTopGainersLosersFlow(Query<MarketMoversInput, MarketMoversOutput> operation) {
        query =
                new QueryStep<
                        MarketMoversInput,
                        MarketMoversInput,
                        MarketMoversOutput,
                        GetTopGainersLosersResult>(
                        AlphaVantageSteps.newGetTopGainersLosersStep(
                                        "GetTopGainersLosers",
                                        MarketMoversInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Read the leading US market movers."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnMarketMoversOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageGetTopGainersLosers";
    }

    @Override
    public StepList<MarketMoversInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alphavantage group-label:"AlphaVantage"
    // dex:explanation text:"Return the selected AlphaVantage result."
    public static final class ReturnMarketMoversOutput implements Step<GetTopGainersLosersResult> {
        @Override
        public Class<GetTopGainersLosersResult> getInputType() {
            return GetTopGainersLosersResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTopGainersLosersResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
