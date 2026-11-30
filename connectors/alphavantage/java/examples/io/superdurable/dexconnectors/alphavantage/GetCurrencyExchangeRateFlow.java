// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.alphavantage.AlphaVantageSteps.*;
import io.superdurable.dexconnectors.sdk.*;

/** Read the exchange rate for a currency pair. */
public final class GetCurrencyExchangeRateFlow implements Flow<CurrencyPairInput> {
    private final QueryStep<
                    CurrencyPairInput,
                    CurrencyPairInput,
                    CurrencyExchangeRateOutput,
                    GetCurrencyExchangeRateResult>
            query;
    private final ReturnCurrencyExchangeRateOutput complete =
            new ReturnCurrencyExchangeRateOutput();

    /** Bind the AlphaVantage query when the Worker registers this Flow. */
    public GetCurrencyExchangeRateFlow(
            Query<CurrencyPairInput, CurrencyExchangeRateOutput> operation) {
        query =
                new QueryStep<
                        CurrencyPairInput,
                        CurrencyPairInput,
                        CurrencyExchangeRateOutput,
                        GetCurrencyExchangeRateResult>(
                        AlphaVantageSteps.newGetCurrencyExchangeRateStep(
                                        "GetCurrencyExchangeRate",
                                        CurrencyPairInput.class,
                                        new StepAnnotations(
                                                "alphavantage",
                                                "AlphaVantage",
                                                "Read the exchange rate for a currency pair."),
                                        operation,
                                        new ConnectionRef("alphavantage", "alphavantage"),
                                        input -> input)
                                .branch("found", ReturnCurrencyExchangeRateOutput.class)
                                .build()) {};
    }

    @Override
    public String getFlowType() {
        return "JavaAlphaVantageGetCurrencyExchangeRate";
    }

    @Override
    public StepList<CurrencyPairInput> getSteps() {
        return StepList.startStep(query).otherSteps(complete);
    }

    @Override
    public PersistenceSchema getPersistenceSchema() {
        return PersistenceSchema.of();
    }

    // dex:group group-id:alphavantage group-label:"AlphaVantage"
    // dex:explanation text:"Return the selected AlphaVantage result."
    public static final class ReturnCurrencyExchangeRateOutput
            implements Step<GetCurrencyExchangeRateResult> {
        @Override
        public Class<GetCurrencyExchangeRateResult> getInputType() {
            return GetCurrencyExchangeRateResult.class;
        }

        @Override
        public StepDecision execute(Context context, GetCurrencyExchangeRateResult result) {
            return StepDecision.gracefulComplete(result.getValue());
        }
    }
}
