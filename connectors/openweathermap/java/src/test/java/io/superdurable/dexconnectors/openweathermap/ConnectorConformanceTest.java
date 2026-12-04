// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.openweathermap;

import com.fasterxml.jackson.databind.JsonNode;

import io.superdurable.dexconnectors.conformance.QueryScenarios;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.sdk.providerhttp.ProviderHttpTransport;

import java.util.*;

class ConnectorConformanceTest extends QueryScenarios {
    ConnectorConformanceTest() {
        super(
                "../../../conformance/connectors/openweathermap/scenarios.json",
                "https://api.openweathermap.org",
                "openweathermap",
                new HashSet<>(Arrays.asList("getCurrentWeather", "getForecast")),
                "test-key-123",
                "getCurrentWeather-missing-key",
                "getForecast-oversized");
    }

    @Override
    protected QueryAttempt<?> invokeScenario(
            Call call,
            JsonNode scenario,
            CredentialProvider<SecretString> credentials,
            ProviderHttpTransport transport,
            int limit)
            throws Exception {
        OpenWeatherMapClient client =
                new OpenWeatherMapClient(
                        credentials, "https://api.openweathermap.org", transport, limit);
        JsonNode input = scenario.required("input");
        switch (scenario.required("operation").asText()) {
            case "getCurrentWeather":
                return client.getCurrentWeather()
                        .invoke(
                                call,
                                OpenWeatherMapClient.JSON.treeToValue(input, WeatherInput.class));
            case "getForecast":
                return client.getForecast()
                        .invoke(
                                call,
                                OpenWeatherMapClient.JSON.treeToValue(input, WeatherInput.class));
            default:
                throw new AssertionError("Unknown OpenWeatherMap operation");
        }
    }
}
