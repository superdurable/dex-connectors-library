// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.tushare.GetTradingDayFlow.TradingDayRequest;
import io.superdurable.dexconnectors.tushare.TradingDaySteps.*;

/** Look up one Chinese exchange trading date. */
public final class GetTradingDayFlow implements Flow<TradingDayRequest> {
    /** Form input for this Tushare Flow. */
    public static final class TradingDayRequest {
        /** Exchange identifier, SSE, SZSE, or BSE. */
        public String exchange;

        /** Gregorian calendar date in YYYYMMDD format. */
        public String date;

        /** Create a request for Dex Web. */
        public TradingDayRequest() {}

        /** Select the calendar date to query. */
        public TradingDayRequest(String exchange, String date) {
            this.exchange = exchange;
            this.date = date;
        }
    }

    private final QueryStep<
                    TradingDayRequest, GetTradingDayInput, GetTradingDayOutput, GetTradingDayResult>
            query;
    private final ReturnGetTradingDayOutput complete = new ReturnGetTradingDayOutput();

    /** Bind the Tushare query when the Worker registers this Flow. */
    public GetTradingDayFlow(Query<GetTradingDayInput, GetTradingDayOutput> operation) {
        query =
                new QueryStep<
                        TradingDayRequest,
                        GetTradingDayInput,
                        GetTradingDayOutput,
                        GetTradingDayResult>(
                        TradingDaySteps.newGetTradingDayStep(
                                        "GetTradingDay",
                                        TradingDayRequest.class,
                                        new StepAnnotations(
                                                "calendar",
                                                "Tushare trading calendar",
                                                "Look up the trading status of the exchange on the requested date."),
                                        operation,
                                        new ConnectionRef("tushare", "tushare"),
                                        input -> new GetTradingDayInput(input.exchange, input.date))
                                .branch("found", ReturnGetTradingDayOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaTushareGetTradingDay";
    }

    @Override
    public StepList<TradingDayRequest> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:calendar group-label:"Tushare trading calendar"
    // dex:explanation text:"Return the Tushare result."
    public static final class ReturnGetTradingDayOutput implements Step<GetTradingDayResult> {
        @Override
        public Class<GetTradingDayResult> getInputType() {
            return GetTradingDayResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetTradingDayResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
