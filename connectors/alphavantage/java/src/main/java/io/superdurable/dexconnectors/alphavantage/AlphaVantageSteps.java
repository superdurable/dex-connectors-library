// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.annotation.*;

import io.superdurable.dexconnectors.sdk.*;

import java.util.function.Function;

/** Operation-specific Dex Step factories for AlphaVantage. */
public final class AlphaVantageSteps {
    private AlphaVantageSteps() {}

    /** Concrete Dex Step input for a GetGlobalQuote result. */
    public static final class GetGlobalQuoteResult extends QueryResult<GlobalQuoteOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetGlobalQuoteResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") GlobalQuoteOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetGlobalQuote query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, StockInput, GlobalQuoteOutput, GetGlobalQuoteResult>
                    newGetGlobalQuoteStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<StockInput, GlobalQuoteOutput> operation,
                            ConnectionRef connection,
                            Function<I, StockInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetGlobalQuoteResult::new);
    }

    /** Concrete Dex Step input for a GetTimeSeriesDaily result. */
    public static final class GetTimeSeriesDailyResult extends QueryResult<DailySeriesOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetTimeSeriesDailyResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") DailySeriesOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetTimeSeriesDaily query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, StockInput, DailySeriesOutput, GetTimeSeriesDailyResult>
                    newGetTimeSeriesDailyStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<StockInput, DailySeriesOutput> operation,
                            ConnectionRef connection,
                            Function<I, StockInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTimeSeriesDailyResult::new);
    }

    /** Concrete Dex Step input for a SearchSymbols result. */
    public static final class SearchSymbolsResult extends QueryResult<SymbolSearchOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public SearchSymbolsResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") SymbolSearchOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the SearchSymbols query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, SymbolSearchInput, SymbolSearchOutput, SearchSymbolsResult>
                    newSearchSymbolsStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<SymbolSearchInput, SymbolSearchOutput> operation,
                            ConnectionRef connection,
                            Function<I, SymbolSearchInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                SearchSymbolsResult::new);
    }

    /** Concrete Dex Step input for a GetCurrencyExchangeRate result. */
    public static final class GetCurrencyExchangeRateResult
            extends QueryResult<CurrencyExchangeRateOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetCurrencyExchangeRateResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") CurrencyExchangeRateOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetCurrencyExchangeRate query to a named connection and configure its branch
     * targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I,
                            CurrencyPairInput,
                            CurrencyExchangeRateOutput,
                            GetCurrencyExchangeRateResult>
                    newGetCurrencyExchangeRateStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<CurrencyPairInput, CurrencyExchangeRateOutput> operation,
                            ConnectionRef connection,
                            Function<I, CurrencyPairInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetCurrencyExchangeRateResult::new);
    }

    /** Concrete Dex Step input for a GetMarketStatus result. */
    public static final class GetMarketStatusResult extends QueryResult<MarketStatusOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetMarketStatusResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MarketStatusOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetMarketStatus query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<I, MarketStatusInput, MarketStatusOutput, GetMarketStatusResult>
                    newGetMarketStatusStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<MarketStatusInput, MarketStatusOutput> operation,
                            ConnectionRef connection,
                            Function<I, MarketStatusInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetMarketStatusResult::new);
    }

    /** Concrete Dex Step input for a GetTopGainersLosers result. */
    public static final class GetTopGainersLosersResult extends QueryResult<MarketMoversOutput> {
        /**
         * Restore the selected branch and its receipt from Dex.
         *
         * @param branch Selected manifest branch.
         * @param value Projected provider result.
         * @param receipt Dex call receipt.
         * @param failure Failure for a non-happy branch, or null on success.
         */
        @JsonCreator
        public GetTopGainersLosersResult(
                @JsonProperty("branch") String branch,
                @JsonProperty("value") MarketMoversOutput value,
                @JsonProperty("receipt") Receipt receipt,
                @JsonProperty("failure") Failure failure) {
            super(branch, value, receipt, failure);
        }
    }

    /**
     * Bind the GetTopGainersLosers query to a named connection and configure its branch targets.
     *
     * @param <I> Application Step input type.
     * @param stepType Stable Step name in the Flow.
     * @param inputType Runtime class for decoding the Step input.
     * @param annotations Group and explanation displayed in the Flow graph.
     * @param operation Bound AlphaVantage operation.
     * @param connection Reference to the project’s AlphaVantage connection.
     * @param mapInput Maps the application input to the provider operation input.
     * @return Step builder for selecting the consuming Flow’s branch targets.
     */
    public static <I>
            QueryStep.ConfigBuilder<
                            I, MarketMoversInput, MarketMoversOutput, GetTopGainersLosersResult>
                    newGetTopGainersLosersStep(
                            String stepType,
                            Class<I> inputType,
                            StepAnnotations annotations,
                            Query<MarketMoversInput, MarketMoversOutput> operation,
                            ConnectionRef connection,
                            Function<I, MarketMoversInput> mapInput) {
        if (!"alphavantage".equals(connection.getProvider())) {
            throw new IllegalArgumentException("AlphaVantage connection provider is invalid");
        }
        return QueryStep.newConfig(
                stepType,
                inputType,
                annotations,
                operation,
                connection,
                mapInput,
                GetTopGainersLosersResult::new);
    }
}
