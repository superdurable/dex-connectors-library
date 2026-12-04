// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read compact daily prices for a ticker. */
public final class GetTimeSeriesDailyFlow implements Flow<StockInput> {
    private final QueryStep<StockInput, StockInput, DailySeriesOutput, GetTimeSeriesDailyResult>
            query;
    private final ReturnDailySeriesOutput complete = new ReturnDailySeriesOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public GetTimeSeriesDailyFlow(Query<StockInput, DailySeriesOutput> operation) {
        query =
                new QueryStep<StockInput, StockInput, DailySeriesOutput, GetTimeSeriesDailyResult>(
                        AlphaVantageSteps.newGetTimeSeriesDailyStep(
                                        "GetTimeSeriesDaily",
                                        StockInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Read compact daily prices for a ticker."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnDailySeriesOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageGetTimeSeriesDaily";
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
    public static final class ReturnDailySeriesOutput implements Step<GetTimeSeriesDailyResult> {
        @Override
        public Class<GetTimeSeriesDailyResult> getInputType() {
            return GetTimeSeriesDailyResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTimeSeriesDailyResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
