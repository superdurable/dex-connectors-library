// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.alphavantage;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    static final String ORIGIN = "https://www.alphavantage.co";

    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/alphavantage/scenarios.json",
                ORIGIN,
                "alphavantage",
                new HashSet<>(
                        Arrays.asList(
                                "getGlobalQuote",
                                "getTimeSeriesDaily",
                                "searchSymbols",
                                "getCurrencyExchangeRate",
                                "getMarketStatus",
                                "getTopGainersLosers")),
                "",
                "",
                "");
    }

    private AlphaVantageClient client(JsonNode scenario, ProviderHttpTransport http) {
        String name = scenario.required("name").asText();
        return new AlphaVantageClient(
                call -> name.endsWith("-missing-key") ? null : new SecretString("test-key-123"),
                http,
                name.endsWith("-over-limit") ? 12 : 1048576,
                ORIGIN);
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credential,
            ProviderHttpTransport http,
            int limit)
            throws Exception {
        AlphaVantageClient client = client(scenario, http);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getGlobalQuote":
                return client.getGlobalQuote()
                        .invoke(call, AlphaVantageClient.JSON.treeToValue(input, StockInput.class));
            case "getTimeSeriesDaily":
                return client.getTimeSeriesDaily()
                        .invoke(call, AlphaVantageClient.JSON.treeToValue(input, StockInput.class));
            case "searchSymbols":
                return client.searchSymbols()
                        .invoke(
                                call,
                                AlphaVantageClient.JSON.treeToValue(
                                        input, SymbolSearchInput.class));
            case "getCurrencyExchangeRate":
                return client.getCurrencyExchangeRate()
                        .invoke(
                                call,
                                AlphaVantageClient.JSON.treeToValue(
                                        input, CurrencyPairInput.class));
            case "getMarketStatus":
                return client.getMarketStatus()
                        .invoke(
                                call,
                                AlphaVantageClient.JSON.treeToValue(
                                        input, MarketStatusInput.class));
            case "getTopGainersLosers":
                return client.getTopGainersLosers()
                        .invoke(
                                call,
                                AlphaVantageClient.JSON.treeToValue(
                                        input, MarketMoversInput.class));
            default:
                throw new AssertionError("unknown AlphaVantage query");
        }
    }
}
