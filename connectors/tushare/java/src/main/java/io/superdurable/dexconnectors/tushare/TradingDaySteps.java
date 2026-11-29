// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.tushare;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for Tushare. */
public final class TradingDaySteps {
    private TradingDaySteps() {}

    /** Concrete Dex Step input for a GetTradingDay result. */
    public static final class GetTradingDayResult extends QueryResult<GetTradingDayOutput> {
        /** Restore the selected branch and its receipt from Dex. */
        @JsonCreator
        public GetTradingDayResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GetTradingDayOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /** Bind the GetTradingDay query to a named connection and configure its branch targets. */
    public static <I>
            QueryStep.ConfigBuilder<I, GetTradingDayInput, GetTradingDayOutput, GetTradingDayResult>
                    newGetTradingDayStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<GetTradingDayInput, GetTradingDayOutput> operation,
                            ConnectionRef connection,
                            Function<I, GetTradingDayInput> mapInput) {
        if (!"tushare".equals(connection.getProvider())) {
            throw new IllegalArgumentException("Tushare connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTradingDayResult::new);
    }
}
